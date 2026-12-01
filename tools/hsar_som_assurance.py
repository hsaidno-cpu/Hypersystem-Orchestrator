#!/usr/bin/env python3
"""Evidence assurance for HSAR-SOM. All trust decisions fail closed."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "contracts" / "hsar-som-assurance-policy.json"


class AssuranceError(ValueError):
    pass


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def parse_time(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp is not a string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def load_policy() -> dict[str, Any]:
    try:
        value = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AssuranceError(f"cannot load assurance policy: {exc}") from exc
    required = {"minimum_independent_runs", "minimum_independent_evaluators",
                "minimum_independent_evaluator_keys", "minimum_evaluation_samples",
                "minimum_wilson_lower_bound", "performance_evidence_types",
                "source_evidence_type", "maximum_future_clock_skew_seconds"}
    if not required.issubset(value):
        raise AssuranceError("assurance policy is incomplete")
    return value


def validate_trusted_keys(value: dict[str, Any]) -> dict[str, Any]:
    """Validate role-scoped keys and reject duplicate secrets under different IDs."""
    required_fields = {"secret", "allowed_evidence_types"}
    if not isinstance(value, dict) or not value:
        raise AssuranceError("trusted evidence keys must be a non-empty role-scoped key map")
    seen_secret_digests: set[str] = set()
    for key_id, config in value.items():
        if (not isinstance(key_id, str) or not isinstance(config, dict)
                or not required_fields.issubset(config)
                or not isinstance(config["secret"], str) or not config["secret"]
                or not isinstance(config["allowed_evidence_types"], list)
                or not config["allowed_evidence_types"]
                or any(not isinstance(item, str) for item in config["allowed_evidence_types"])):
            raise AssuranceError("each trusted key must define a secret and non-empty allowed_evidence_types")
        secret_digest = hashlib.sha256(config["secret"].encode("utf-8")).hexdigest()
        if secret_digest in seen_secret_digests:
            raise AssuranceError("trusted key IDs must not reuse the same secret")
        seen_secret_digests.add(secret_digest)
        allowed = set(config["allowed_evidence_types"])
        if "source_snapshot" in allowed and allowed != {"source_snapshot"}:
            raise AssuranceError("source_snapshot keys must be scoped only to source_snapshot")
        if "decision_receipt" in allowed and allowed != {"decision_receipt"}:
            raise AssuranceError("decision_receipt keys must be scoped only to decision_receipt")
    return value


def load_trusted_keys() -> dict[str, str]:
    """Load verifier secrets from the runtime environment; never from the repository."""
    raw = os.environ.get("HSAR_EVIDENCE_HMAC_KEYS_JSON", "")
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AssuranceError("HSAR_EVIDENCE_HMAC_KEYS_JSON is not valid JSON") from exc
    return validate_trusted_keys(value)


def _signed_payload(record: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record.items()
            if key not in {"evidence_digest", "signature"}}


def sign_attestation(record: dict[str, Any], key_id: str,
                     trusted_keys: dict[str, Any]) -> dict[str, Any]:
    """Return a canonical HMAC-signed evidence record using a role-scoped key."""
    trusted_keys = validate_trusted_keys(trusted_keys)
    config = trusted_keys.get(key_id)
    if not isinstance(config, dict) or record.get("evidence_type") not in config.get("allowed_evidence_types", []):
        raise AssuranceError(f"signing key is absent or not authorized for {record.get('evidence_type')}")
    payload = {**_signed_payload(record), "key_id": key_id}
    evidence_digest = digest(payload)
    material = canonical({**payload, "evidence_digest": evidence_digest}).encode("utf-8")
    signature = hmac.new(config["secret"].encode("utf-8"), material, hashlib.sha256).hexdigest()
    return {**payload, "evidence_digest": evidence_digest, "signature": signature}


def verify_attestation(record: dict[str, Any], trusted_keys: dict[str, str],
                       now: datetime, policy: dict[str, Any]) -> tuple[bool, str]:
    key_id = record.get("key_id")
    key_config = trusted_keys.get(key_id) if isinstance(key_id, str) else None
    if not isinstance(key_config, dict) or not key_config.get("secret"):
        return False, "UNTRUSTED_VERIFIER_KEY"
    allowed_types = key_config.get("allowed_evidence_types", [])
    if record.get("evidence_type") not in allowed_types:
        return False, "VERIFIER_KEY_SCOPE_MISMATCH"
    secret = key_config["secret"]
    try:
        observed = parse_time(record["observed_at"])
        expires = parse_time(record["expires_at"])
        current = now.astimezone(timezone.utc)
    except (KeyError, TypeError, ValueError):
        return False, "INVALID_EVIDENCE_TIMESTAMP"
    if observed > current:
        skew = (observed - current).total_seconds()
        if skew > int(policy["maximum_future_clock_skew_seconds"]):
            return False, "EVIDENCE_FROM_FUTURE"
    if expires <= current:
        return False, "EVIDENCE_EXPIRED"
    if expires <= observed:
        return False, "INVALID_EVIDENCE_VALIDITY_WINDOW"
    payload = _signed_payload(record)
    expected_digest = digest(payload)
    if not hmac.compare_digest(str(record.get("evidence_digest", "")), expected_digest):
        return False, "EVIDENCE_DIGEST_MISMATCH"
    signed_material = canonical({**payload, "evidence_digest": expected_digest}).encode("utf-8")
    expected_signature = hmac.new(secret.encode("utf-8"), signed_material, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(str(record.get("signature", "")), expected_signature):
        return False, "EVIDENCE_SIGNATURE_INVALID"
    return True, "VERIFIED"


def wilson_lower_bound(successes: int, samples: int, z: float = 1.96) -> float:
    if samples <= 0 or successes < 0 or successes > samples:
        return 0.0
    p = successes / samples
    z2 = z * z
    denominator = 1 + z2 / samples
    center = p + z2 / (2 * samples)
    margin = z * ((p * (1 - p) / samples + z2 / (4 * samples * samples)) ** 0.5)
    return max(0.0, (center - margin) / denominator)


def _freshness(record: dict[str, Any], now: datetime) -> float:
    observed = parse_time(record["observed_at"])
    expires = parse_time(record["expires_at"])
    total = max(1.0, (expires - observed).total_seconds())
    remaining = max(0.0, (expires - now.astimezone(timezone.utc)).total_seconds())
    return min(1.0, remaining / total)


def assess_graph(graph: dict[str, Any], evaluation_profile: str,
                 trusted_keys: dict[str, str] | None = None,
                 now: datetime | None = None) -> dict[str, Any]:
    """Derive assurance states. Caller-supplied status labels are never trusted."""
    trusted_keys = trusted_keys if trusted_keys is not None else load_trusted_keys()
    if trusted_keys:
        trusted_keys = validate_trusted_keys(trusted_keys)
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise AssuranceError("assessment time must be timezone-aware")
    policy = load_policy()
    evidence_by_id: dict[str, dict[str, Any]] = {}
    for item in graph.get("evidence_records", []):
        evidence_id = item.get("evidence_id")
        if not isinstance(evidence_id, str) or evidence_id in evidence_by_id:
            raise AssuranceError("evidence_id is missing or duplicated")
        evidence_by_id[evidence_id] = item

    verified: dict[str, tuple[bool, str]] = {}
    for evidence_id, record in evidence_by_id.items():
        verified[evidence_id] = verify_attestation(record, trusted_keys, now, policy)

    profiles: list[dict[str, Any]] = []
    by_component_capability: dict[tuple[str, str], dict[str, Any]] = {}
    for component in graph["components"]:
        component_id = component["component_id"]
        for claim in component["capabilities"]:
            capability_id = claim["capability_id"]
            refs = claim.get("evidence_refs", [])
            referenced = [evidence_by_id[x] for x in refs if x in evidence_by_id]
            reference_gaps = sorted(set(refs) - set(evidence_by_id))
            matching: list[dict[str, Any]] = []
            invalid_reasons: list[str] = []
            for record in referenced:
                if record.get("component_id") != component_id or record.get("capability_id") != capability_id:
                    invalid_reasons.append("EVIDENCE_SUBJECT_MISMATCH")
                    continue
                ok, reason = verified[record["evidence_id"]]
                if not ok:
                    invalid_reasons.append(reason)
                    continue
                matching.append(record)
            source_binding = claim.get("source_binding")
            source_digest = digest(source_binding) if source_binding else None
            source_records = [
                item for item in matching
                if item.get("evidence_type") == policy["source_evidence_type"]
                and item.get("outcome") == "PASS"
                and source_binding is not None
                and item.get("source_binding") == source_binding
                and item.get("source_binding_digest") == source_digest
            ]
            latest_source = max(source_records, key=lambda x: parse_time(x["observed_at"])) if source_records else None
            performance_records = [
                item for item in matching
                if item.get("evidence_type") in policy["performance_evidence_types"]
                and item.get("outcome") in {"PASS", "FAIL"}
                and item.get("source_binding_digest") == source_digest
                and isinstance(item.get("evaluation"), dict)
                and item["evaluation"].get("evaluation_profile") == evaluation_profile
                and item["evaluation"].get("sample_size", 0) > 0
                and 0 <= item["evaluation"].get("success_count", -1) <= item["evaluation"].get("sample_size", 0)
            ] if latest_source else []
            run_ids = [item["evaluation"]["run_id"] for item in performance_records]
            if len(run_ids) != len(set(run_ids)):
                invalid_reasons.append("DUPLICATE_PERFORMANCE_RUN_ID")
            runs = set(run_ids)
            samples = sum(int(item["evaluation"]["sample_size"]) for item in performance_records)
            successes = sum(int(item["evaluation"]["success_count"]) for item in performance_records)
            lower_bound = wilson_lower_bound(successes, samples)
            required_runs = int(policy["minimum_independent_runs"])
            evaluator_ids = {item["evaluation"]["evaluator_id"] for item in performance_records}
            evaluator_key_ids = {item["key_id"] for item in performance_records}
            required_evaluators = int(policy["minimum_independent_evaluators"])
            required_evaluator_keys = int(policy["minimum_independent_evaluator_keys"])
            required_samples = int(policy["minimum_evaluation_samples"])
            minimum_lcb = float(policy["minimum_wilson_lower_bound"])
            if not latest_source:
                state = "CAPABILITY_CLAIMED"
                reasons = ["NO_CURRENT_VERIFIED_SOURCE_ATTESTATION"]
            elif (all(item.get("outcome") == "PASS" for item in performance_records)
                  and len(runs) >= required_runs and len(evaluator_ids) >= required_evaluators
                  and len(evaluator_key_ids) >= required_evaluator_keys
                  and samples >= required_samples and lower_bound >= minimum_lcb):
                state = "CAPABILITY_PERFORMANCE_VALIDATED"
                reasons = []
            else:
                state = "CAPABILITY_EVIDENCE_VERIFIED"
                failure_reason = (
                    "PERFORMANCE_EVALUATION_FAILED"
                    if any(item.get("outcome") == "FAIL" for item in performance_records)
                    else "PERFORMANCE_EVIDENCE_BELOW_VALIDATION_THRESHOLD"
                )
                reasons = [failure_reason]
            if reference_gaps:
                reasons.append("UNRESOLVED_EVIDENCE_REFERENCES")
            if invalid_reasons:
                reasons.extend(sorted(set(invalid_reasons)))
            # Any dangling, mismatched, invalid or duplicate evidence reference taints the
            # whole capability assertion. A valid record must not mask a bad reference.
            if reference_gaps or invalid_reasons:
                state = "CAPABILITY_CLAIMED"
            source_freshness = _freshness(latest_source, now) if latest_source else 0.0
            evaluation_freshness = min(
                (_freshness(item, now) for item in performance_records), default=0.0)
            profile = {
                "component_id": component_id,
                "capability_id": capability_id,
                "assurance_state": state,
                "source_binding": source_binding,
                "source_binding_digest": source_digest,
                "source_version": (source_binding or {}).get("package_version"),
                "source_commit_sha": (source_binding or {}).get("commit_sha"),
                "source_repository": (source_binding or {}).get("canonical_repository"),
                "source_path": (source_binding or {}).get("source_path"),
                "verified_source_evidence_ids": sorted(x["evidence_id"] for x in source_records),
                "verified_performance_evidence_ids": sorted(x["evidence_id"] for x in performance_records),
                "performance_profile": evaluation_profile,
                "performance": {
                    "sample_count": samples,
                    "success_count": successes,
                    "independent_run_count": len(runs),
                    "independent_evaluator_count": len(evaluator_ids),
                    "independent_evaluator_key_count": len(evaluator_key_ids),
                    "success_rate": round(successes / samples, 6) if samples else None,
                    "wilson_lower_bound_95": round(lower_bound, 6) if samples else None,
                    "minimum_samples": required_samples,
                    "minimum_runs": required_runs,
                    "minimum_evaluators": required_evaluators,
                    "minimum_evaluator_keys": required_evaluator_keys,
                    "minimum_wilson_lower_bound": minimum_lcb
                },
                "source_freshness": round(source_freshness, 6),
                "performance_freshness": round(evaluation_freshness, 6),
                "freshness_state": "CURRENT" if latest_source else "UNVERIFIED",
                "failure_reasons": sorted(set(reasons))
            }
            profiles.append(profile)
            by_component_capability[(component_id, capability_id)] = profile
    return {
        "policy_version": policy.get("policy_version", "1.0.0"),
        "evaluation_profile": evaluation_profile,
        "assessed_at": now.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "trusted_key_ids": sorted(trusted_keys),
        "profiles": profiles,
        "profile_index": by_component_capability
    }
