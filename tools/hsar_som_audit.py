#!/usr/bin/env python3
"""HSAR-SOM receipt and context-reference integration with the existing HSO AuditLog."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid
from pathlib import Path
from typing import Any

from tools.hsar_som_assurance import canonical, digest


class SomAuditError(ValueError):
    pass


def _audit_class():
    # Reuse HSO's existing hash-chained JSONL ledger; do not create a parallel ledger.
    from tools.hso_super_orchestrator import AuditLog
    return AuditLog


def _events(path: Path) -> tuple[list[dict[str, Any]], str]:
    AuditLog = _audit_class()
    valid, head = AuditLog.verify(path)
    if not valid:
        raise SomAuditError(f"HSO audit ledger integrity check failed: {head}")
    try:
        events = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except (OSError, json.JSONDecodeError) as exc:
        raise SomAuditError(f"cannot read HSO audit ledger: {exc}") from exc
    return events, head


def _receipt_content(receipt: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value for key, value in receipt.items()
        if key not in {
            "receipt_digest", "receipt_signature", "receipt_signing_key_id", "audit_anchor"
        }
    }


def _signature_material(content: dict[str, Any], receipt_digest: str, key_id: str) -> bytes:
    return canonical({
        "key_id": key_id,
        "receipt_digest": receipt_digest,
        "receipt": content,
    }).encode("utf-8")


def seal_receipt(receipt: dict[str, Any], trusted_keys: dict[str, Any]) -> dict[str, Any]:
    """Seal the immutable receipt payload with a role-scoped decision_receipt key."""
    content = _receipt_content(receipt)
    receipt_digest = digest(content)
    candidates = sorted(
        key_id for key_id, config in trusted_keys.items()
        if isinstance(config, dict)
        and isinstance(config.get("secret"), str)
        and config.get("secret")
        and "decision_receipt" in config.get("allowed_evidence_types", [])
    )
    requested_key_id = os.environ.get("HSAR_SOM_DECISION_SIGNING_KEY_ID")
    if requested_key_id:
        candidates = [item for item in candidates if item == requested_key_id]
    elif len(candidates) > 1:
        # Never choose an identity implicitly when multiple decision signers are trusted.
        candidates = []
    if not candidates:
        return {
            **content,
            "receipt_digest": receipt_digest,
            "receipt_signing_key_id": None,
            "receipt_signature": None,
            "audit_anchor": None,
        }
    key_id = candidates[0]
    secret = trusted_keys[key_id]["secret"]
    signature = hmac.new(
        secret.encode("utf-8"),
        _signature_material(content, receipt_digest, key_id),
        hashlib.sha256,
    ).hexdigest()
    return {
        **content,
        "receipt_digest": receipt_digest,
        "receipt_signing_key_id": key_id,
        "receipt_signature": signature,
        "audit_anchor": None,
    }


def _receipt_chunks(receipt: dict[str, Any]) -> list[str]:
    # Existing AuditLog redacts strings longer than 512 bytes. Keep each canonical
    # JSON chunk below that threshold so the complete signed receipt is preserved.
    payload = canonical(receipt)
    return [payload[index:index + 400] for index in range(0, len(payload), 400)] or ["{}"]


def _decision_trace(receipt: dict[str, Any]) -> dict[str, Any]:
    return {
        "decision_id": receipt["decision_id"],
        "decision_status": receipt["decision_status"],
        "leadership": receipt["leadership"],
        "team_members": receipt["team_members"],
        "collaboration_relationships": receipt["collaboration_relationships"],
        "team_capability_coverage": receipt["team_capability_coverage"],
        "missing_capabilities": receipt["missing_capabilities"],
    }


def append_decision_receipt(receipt: dict[str, Any], ledger_path: str | Path) -> dict[str, Any]:
    """Append a sealed decision to the same HSO audit chain and return its exact anchor."""
    if not receipt.get("receipt_signature") or not receipt.get("receipt_signing_key_id"):
        raise SomAuditError("decision receipt has no trusted signature")
    path = Path(ledger_path).expanduser().resolve()
    AuditLog = _audit_class()
    log = AuditLog(path, "HSAR-SOM-" + uuid.uuid4().hex)
    event = log.emit(
        "HSAR_SOM_DECISION_RECORDED",
        None,
        decision_id=receipt["decision_id"],
        receipt_digest=receipt["receipt_digest"],
        receipt_signature=receipt["receipt_signature"],
        receipt_signing_key_id=receipt["receipt_signing_key_id"],
        graph_digest=receipt["graph_digest"],
        task_digest=receipt["task_digest"],
        handoff_digest=receipt["handoff_digest"],
        decision_trace=_decision_trace(receipt),
        receipt_payload_chunks=_receipt_chunks(receipt),
    )
    return {
        "ledger_path": str(path),
        "event_id": event["event_id"],
        "event_hash": event["event_hash"],
        "sequence": event["sequence"],
    }


def verify_receipt(
    receipt: dict[str, Any],
    trusted_keys: dict[str, Any],
    ledger_path: str | Path | None,
) -> tuple[bool, str]:
    """Verify strict receipt digest/signature and the exact event in the HSO ledger."""
    key_id = receipt.get("receipt_signing_key_id")
    config = trusted_keys.get(key_id) if isinstance(key_id, str) else None
    if not isinstance(config, dict) or "decision_receipt" not in config.get("allowed_evidence_types", []):
        return False, "UNTRUSTED_DECISION_RECEIPT_SIGNER"
    secret = config.get("secret")
    if not isinstance(secret, str) or not secret:
        return False, "DECISION_RECEIPT_SIGNER_KEY_MISSING"
    content = _receipt_content(receipt)
    expected_digest = digest(content)
    if not hmac.compare_digest(str(receipt.get("receipt_digest", "")), expected_digest):
        return False, "DECISION_RECEIPT_DIGEST_MISMATCH"
    expected_signature = hmac.new(
        secret.encode("utf-8"),
        _signature_material(content, expected_digest, key_id),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(str(receipt.get("receipt_signature", "")), expected_signature):
        return False, "DECISION_RECEIPT_SIGNATURE_INVALID"
    anchor = receipt.get("audit_anchor")
    if not isinstance(anchor, dict) or ledger_path is None:
        return False, "DECISION_RECEIPT_NOT_ANCHORED"
    path = Path(ledger_path).expanduser().resolve()
    if anchor.get("ledger_path") != str(path):
        return False, "DECISION_RECEIPT_LEDGER_PATH_MISMATCH"
    try:
        events, _ = _events(path)
    except SomAuditError:
        return False, "DECISION_RECEIPT_LEDGER_INVALID"
    event = next((item for item in events if item.get("event_id") == anchor.get("event_id")), None)
    if not event:
        return False, "DECISION_RECEIPT_LEDGER_EVENT_MISSING"
    details = event.get("details", {})
    chunks = details.get("receipt_payload_chunks")
    try:
        stored_receipt = json.loads("".join(chunks)) if isinstance(chunks, list) and all(
            isinstance(chunk, str) and len(chunk) <= 400 for chunk in chunks
        ) else None
    except (json.JSONDecodeError, TypeError):
        stored_receipt = None
    if (
        not isinstance(stored_receipt, dict)
        or _receipt_content(stored_receipt) != content
        or stored_receipt.get("receipt_digest") != expected_digest
        or stored_receipt.get("receipt_signature") != expected_signature
        or stored_receipt.get("receipt_signing_key_id") != key_id
        or stored_receipt.get("audit_anchor") is not None
        or event.get("event_type") != "HSAR_SOM_DECISION_RECORDED"
        or event.get("event_hash") != anchor.get("event_hash")
        or event.get("sequence") != anchor.get("sequence")
        or details.get("decision_id") != receipt.get("decision_id")
        or details.get("receipt_digest") != expected_digest
        or details.get("receipt_signature") != expected_signature
        or details.get("receipt_signing_key_id") != key_id
        or details.get("graph_digest") != receipt.get("graph_digest")
        or details.get("task_digest") != receipt.get("task_digest")
        or details.get("decision_trace") != _decision_trace(receipt)
    ):
        return False, "DECISION_RECEIPT_LEDGER_ANCHOR_MISMATCH"
    return True, "VERIFIED"


def record_context_reference(
    ledger_path: str | Path,
    reference_id: str,
    reference_type: str,
    record_payload: dict[str, Any],
) -> dict[str, Any]:
    """Record an owning-system context snapshot in the existing HSO ledger."""
    if not reference_id or not isinstance(record_payload, dict):
        raise SomAuditError("context reference requires an ID and object payload")
    if record_payload.get("reference_id") != reference_id:
        raise SomAuditError("context reference payload ID does not match")
    if record_payload.get("reference_type") != reference_type:
        raise SomAuditError("context reference payload type does not match")
    path = Path(ledger_path).expanduser().resolve()
    AuditLog = _audit_class()
    log = AuditLog(path, "HSO-REF-" + uuid.uuid4().hex)
    event = log.emit(
        "HSO_CONTEXT_REFERENCE_RECORDED",
        None,
        reference_id=reference_id,
        reference_type=reference_type,
        record_digest=digest(record_payload),
        record_payload=record_payload,
    )
    return {
        "reference_id": reference_id,
        "reference_type": reference_type,
        "ledger_event_id": event["event_id"],
        "ledger_event_hash": event["event_hash"],
        "record_digest": digest(record_payload),
    }


def verify_context_reference_manifest(
    handoff: dict[str, Any],
    ledger_path: str | Path | None,
) -> tuple[bool, str, list[dict[str, Any]]]:
    """Require every handoff reference to resolve to an intact HSO ledger event."""
    if not isinstance(ledger_path, (str, Path)):
        return False, "AUDIT_LEDGER_REQUIRED_FOR_REFERENCE_RECONCILIATION", []
    lists = {
        "completed_work_refs": "work",
        "pending_work_refs": "work",
        "open_risk_refs": "risk",
        "decision_refs": "decision",
        "artifact_refs": "artifact",
        "approval_state_refs": "approval_state",
    }
    expected: dict[str, str] = {}
    for field, ref_type in lists.items():
        values = handoff.get(field)
        if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
            return False, f"INVALID_HANDOFF_REFERENCE_LIST:{field}", []
        if len(values) != len(set(values)):
            return False, f"DUPLICATE_HANDOFF_REFERENCE:{field}", []
        for reference_id in values:
            if reference_id in expected:
                return False, f"REFERENCE_REUSED_ACROSS_TYPES:{reference_id}", []
            expected[reference_id] = ref_type
    manifest = handoff.get("reference_manifest")
    if not isinstance(manifest, list):
        return False, "REFERENCE_MANIFEST_MISSING", []
    manifest_ids = [item.get("reference_id") for item in manifest if isinstance(item, dict)]
    if len(manifest_ids) != len(manifest) or len(manifest_ids) != len(set(manifest_ids)):
        return False, "REFERENCE_MANIFEST_INVALID_OR_DUPLICATED", []
    if set(manifest_ids) != set(expected):
        return False, "REFERENCE_MANIFEST_COVERAGE_MISMATCH", []
    try:
        events, _ = _events(Path(ledger_path).expanduser().resolve())
    except SomAuditError:
        return False, "REFERENCE_LEDGER_INVALID", []
    by_id = {item.get("event_id"): item for item in events}
    verified = []
    for item in manifest:
        reference_id = item["reference_id"]
        expected_type = expected[reference_id]
        if item.get("reference_type") != expected_type:
            return False, f"REFERENCE_TYPE_MISMATCH:{reference_id}", []
        event = by_id.get(item.get("ledger_event_id"))
        if not event or event.get("event_type") != "HSO_CONTEXT_REFERENCE_RECORDED":
            return False, f"REFERENCE_EVENT_MISSING:{reference_id}", []
        details = event.get("details", {})
        payload = details.get("record_payload")
        if (
            event.get("event_hash") != item.get("ledger_event_hash")
            or details.get("reference_id") != reference_id
            or details.get("reference_type") != expected_type
            or details.get("record_digest") != item.get("record_digest")
            or not isinstance(payload, dict)
            or payload.get("reference_id") != reference_id
            or payload.get("reference_type") != expected_type
            or digest(payload) != item.get("record_digest")
        ):
            return False, f"REFERENCE_INTEGRITY_MISMATCH:{reference_id}", []
        verified.append({
            "reference_id": reference_id,
            "reference_type": expected_type,
            "record_digest": item["record_digest"],
            "ledger_event_id": item["ledger_event_id"],
        })
    return True, "VERIFIED", sorted(verified, key=lambda x: x["reference_id"])
