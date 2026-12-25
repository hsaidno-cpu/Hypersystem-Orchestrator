#!/usr/bin/env python3
"""Read-only HSMART ↔ HSO architectural-decision source reconciler.

The tool never mutates either repository, Notion, decision status or approvals.
It emits a report bound to exact repository heads and Git blob identifiers.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ADR_ROW = re.compile(r"^\|\s*(ADR-\d{3})\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")
APPROVAL_ID = re.compile(r"(HSMART-GOV-DEC-\d{4}-\d{2}-\d{2}-\d{3})")
VERSION = re.compile(r"^- \*\*Version:\*\*\s*(.+?)\s*$", re.MULTILINE)


class ReconciliationError(RuntimeError):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_sha(root: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return "UNKNOWN"


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def parse_decision_log(path: Path) -> dict[str, dict[str, str]]:
    """Parse only the canonical ADR index table; retain but ignore historical transcriptions."""
    if not path.is_file():
        raise ReconciliationError(f"Missing HSMART decision index: {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    header = "| ADR | Decision | Status |"
    try:
        header_index = next(index for index, line in enumerate(lines) if line.strip() == header)
    except StopIteration as exc:
        raise ReconciliationError("Canonical ADR index table header is missing") from exc

    records: dict[str, dict[str, str]] = {}
    for line_no, line in enumerate(lines[header_index + 1:], start=header_index + 2):
        if not line.strip():
            break
        if not line.lstrip().startswith("|"):
            break
        match = ADR_ROW.match(line)
        if not match:
            continue
        adr_id, title, status = (part.strip() for part in match.groups())
        if adr_id in records:
            raise ReconciliationError(
                f"Duplicate canonical {adr_id} in DECISION-LOG.md at line {line_no}"
            )
        records[adr_id] = {
            "title": title,
            "status_text": status,
            "line": str(line_no),
        }
    if not records:
        raise ReconciliationError("No ADR rows discovered in canonical HSMART DECISION-LOG.md")
    return records


def normalize_status(value: str) -> str:
    low = value.casefold()
    if "pending" in low or "recommended" in low:
        return "PENDING_APPROVAL"
    if "accepted" in low:
        return "ACCEPTED"
    if "rejected" in low:
        return "REJECTED"
    if "supersed" in low:
        return "SUPERSEDED"
    if "withdraw" in low:
        return "WITHDRAWN"
    if "propos" in low:
        return "PROPOSED"
    return "UNKNOWN"


def parse_adr_detail(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ReconciliationError(f"Missing detailed ADR document: {path}")
    text = path.read_text(encoding="utf-8")
    version_match = VERSION.search(text)
    approval_match = APPROVAL_ID.search(text)
    accepted = bool(re.search(r"ACCEPTED BY GOV-01", text, re.IGNORECASE))
    date_match = re.search(
        r"^- \*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})", text, re.MULTILINE
    )
    owner_match = re.search(
        r"^- \*\*Decision owner:\*\*\s*(.+?)\s*$", text, re.MULTILINE
    )
    encoded = text.encode("utf-8")
    return {
        "status": "ACCEPTED" if accepted else "UNKNOWN",
        "version": version_match.group(1).strip() if version_match else "UNKNOWN",
        "approval_record_id": approval_match.group(1) if approval_match else None,
        "approval_date": date_match.group(1) if date_match else None,
        "decision_owner": owner_match.group(1).strip() if owner_match else None,
        "has_acceptance_statement": accepted,
        "sha256": sha256_bytes(encoded),
        "git_blob_sha": git_blob_sha(encoded),
    }


def load_registry(path: Path, schema_path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ReconciliationError(f"Missing HSO decision registry: {path}")
    if not schema_path.is_file():
        raise ReconciliationError(f"Missing HSO decision registry schema: {schema_path}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ReconciliationError(f"Invalid registry/schema JSON: {exc}") from exc
    try:
        from jsonschema import Draft202012Validator
    except ImportError as exc:
        raise ReconciliationError(
            "jsonschema is required; install the pinned requirements-test.txt dependencies"
        ) from exc
    try:
        Draft202012Validator.check_schema(schema)
    except Exception as exc:
        raise ReconciliationError(f"Invalid decision registry JSON Schema: {exc}") from exc
    validator = Draft202012Validator(schema)
    errors = sorted(
        validator.iter_errors(payload),
        key=lambda error: tuple(str(part) for part in error.absolute_path),
    )
    if errors:
        error = errors[0]
        pointer = "/" + "/".join(str(part) for part in error.absolute_path)
        raise ReconciliationError(
            f"Decision registry schema validation failed at {pointer or '/'}: {error.message}"
        )
    return payload


def check_unique(items: list[dict[str, Any]], key: str, label: str) -> None:
    found: set[str] = set()
    for item in items:
        value = item.get(key)
        if not isinstance(value, str) or not value:
            raise ReconciliationError(f"{label} record has empty {key}")
        if value in found:
            raise ReconciliationError(f"Duplicate {label} identifier: {value}")
        found.add(value)


def reconcile(hsmart_root: Path, registry_path: Path, hso_root: Path) -> dict[str, Any]:
    schema_path = hso_root / "contracts/decision-registry.schema.json"
    registry = load_registry(registry_path, schema_path)
    index_path = hsmart_root / "docs/architecture/DECISION-LOG.md"
    detail_path = hsmart_root / "docs/architecture/adr/ADR-011-implementation-stack-and-infrastructure.md"
    index = parse_decision_log(index_path)
    detail = parse_adr_detail(detail_path)
    hsmart_records = registry.get("hsmart_architectural_decisions", [])
    hso_records = registry.get("hso_governance_decisions", [])
    check_unique(hsmart_records, "adr_id", "HSMART ADR")
    check_unique(hso_records, "record_id", "HSO governance")

    findings: list[dict[str, Any]] = []
    expected_ids = {item["adr_id"] for item in hsmart_records}
    observed_ids = set(index)

    for missing in sorted(expected_ids - observed_ids):
        findings.append({
            "severity": "ERROR",
            "kind": "MISSING_SOURCE",
            "record_id": missing,
            "message": "ADR is registered in HSO but absent from HSMART DECISION-LOG.md.",
        })
    for extra in sorted(observed_ids - expected_ids):
        findings.append({
            "severity": "ERROR",
            "kind": "UNREGISTERED_SOURCE",
            "record_id": extra,
            "message": "HSMART decision index contains an ADR absent from the HSO cross-registry.",
        })

    for item in hsmart_records:
        adr_id = item["adr_id"]
        source = index.get(adr_id)
        if source is None:
            continue
        observed_status = normalize_status(source["status_text"])
        expected_status = item["expected_status"]
        if observed_status != expected_status:
            findings.append({
                "severity": "ERROR",
                "kind": "DRIFT",
                "record_id": adr_id,
                "field": "status",
                "registry_expected": expected_status,
                "hsmart_index_observed": observed_status,
                "source_status_text": source["status_text"],
                "message": "HSMART index status differs from the cross-ecosystem registry snapshot.",
            })
        source_title = re.sub(r"\s+", " ", source["title"]).strip()
        expected_title = re.sub(r"\s+", " ", item["title"]).strip()
        if source_title.casefold() != expected_title.casefold():
            findings.append({
                "severity": "ERROR",
                "kind": "DRIFT",
                "record_id": adr_id,
                "field": "title",
                "registry_expected": expected_title,
                "hsmart_index_observed": source_title,
                "message": "HSMART decision index title differs from the cross-registry title.",
            })

    adr011 = next((x for x in hsmart_records if x["adr_id"] == "ADR-011"), None)
    if adr011 is None:
        findings.append({
            "severity": "ERROR",
            "kind": "MISSING_SOURCE",
            "record_id": "ADR-011",
            "message": "ADR-011 is not registered in the HSO cross-registry.",
        })
    else:
        expected_approval = adr011.get("approval_record_id")
        if (
            not detail["has_acceptance_statement"]
            or detail["status"] != adr011["expected_status"]
        ):
            findings.append({
                "severity": "ERROR",
                "kind": "CONFLICT",
                "record_id": "ADR-011",
                "field": "detailed_status",
                "registry_expected": adr011["expected_status"],
                "detailed_adr_observed": detail["status"],
                "message": "ADR-011 detailed decision evidence conflicts with the registry expectation.",
            })
        if expected_approval and detail["approval_record_id"] != expected_approval:
            findings.append({
                "severity": "ERROR",
                "kind": "CONFLICT",
                "record_id": "ADR-011",
                "field": "approval_record_id",
                "registry_expected": expected_approval,
                "detailed_adr_observed": detail["approval_record_id"],
                "message": "ADR-011 approval reference differs from the registered approval record.",
            })
        if adr011.get("source_version") and detail["version"] != adr011["source_version"]:
            findings.append({
                "severity": "ERROR",
                "kind": "DRIFT",
                "record_id": "ADR-011",
                "field": "version",
                "registry_expected": adr011["source_version"],
                "detailed_adr_observed": detail["version"],
                "message": "ADR-011 detailed version differs from the registry.",
            })

    # HSO governance rows are checked for stable identity and traceable source pages.
    # Their approval/status is not rewritten by the reconciler.
    for row in hso_records:
        if not row.get("notion_page_url", "").startswith("https://"):
            findings.append({
                "severity": "ERROR",
                "kind": "MISSING_SOURCE",
                "record_id": row.get("record_id"),
                "message": "HSO governance record has no resolvable Notion source page URL.",
            })
        if row.get("decision_status") == "ACCEPTED" and not row.get("rationale_summary"):
            findings.append({
                "severity": "ERROR",
                "kind": "MISSING_SOURCE",
                "record_id": row.get("record_id"),
                "message": "Accepted HSO governance record has no rationale summary.",
            })

    errors = [item for item in findings if item["severity"] == "ERROR"]
    if not errors:
        status = "MATCH"
    elif any(x["kind"] == "CONFLICT" for x in errors):
        status = "CONFLICT"
    elif any(x["kind"] in {"MISSING_SOURCE", "UNREGISTERED_SOURCE"} for x in errors):
        status = "MISSING_SOURCE"
    else:
        status = "DRIFT"

    index_bytes = index_path.read_bytes()
    detail_bytes = detail_path.read_bytes()
    registry_bytes = registry_path.read_bytes()
    return {
        "schema_version": "1.0.0",
        "reconciliation_status": status,
        "reconciled_at_utc": datetime.now(timezone.utc).isoformat(),
        "registry_id": registry["registry_id"],
        "registry_version": registry.get("registry_version"),
        "hsmart": {
            "repository": "hsaidno-cpu/HSMART",
            "commit_sha": git_sha(hsmart_root),
            "decision_log_path": "docs/architecture/DECISION-LOG.md",
            "decision_log_blob_sha": git_blob_sha(index_bytes),
            "decision_log_sha256": sha256_bytes(index_bytes),
            "adr_011_path": "docs/architecture/adr/ADR-011-implementation-stack-and-infrastructure.md",
            "adr_011_blob_sha": git_blob_sha(detail_bytes),
            "adr_011_sha256": detail["sha256"],
            "adr_011_detail": detail,
        },
        "hso": {
            "repository": "hsaidno-cpu/Hypersystem-Orchestrator",
            "commit_sha": git_sha(hso_root),
            "registry_path": "docs/governance/decision-registry.json",
            "registry_sha256": sha256_bytes(registry_bytes),
            "hsmart_adr_count": len(hsmart_records),
            "hso_governance_record_count": len(hso_records),
        },
        "summary": {
            "finding_count": len(findings),
            "error_count": len(errors),
            "adr_index_count": len(index),
            "expected_adr_count": len(hsmart_records),
        },
        "findings": findings,
        "authority_boundary": {
            "read_only": True,
            "approvals_mutated": False,
            "source_files_mutated": False,
            "notion_written": False,
            "note": "The workflow reconciles GitHub source snapshots and the versioned HSO registry. Notion write-back is not part of this workflow until a separately authorized and verified integration is configured.",
        },
    }


def write_reports(report: dict[str, Any], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "decision-reconciliation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# HSMART ↔ HSO Decision Reconciliation",
        "",
        f"**Status:** {report['reconciliation_status']}",
        f"**Reconciled UTC:** {report['reconciled_at_utc']}",
        "",
        "## Source revisions",
        "",
        f"- HSMART main SHA: {report['hsmart']['commit_sha']}",
        f"- HSMART decision-log blob SHA: {report['hsmart']['decision_log_blob_sha']}",
        f"- HSMART ADR-011 blob SHA: {report['hsmart']['adr_011_blob_sha']}",
        f"- HSO main SHA: {report['hso']['commit_sha']}",
        f"- HSO registry SHA-256: {report['hso']['registry_sha256']}",
        "",
        "## Summary",
        "",
        f"- HSMART ADR rows: {report['summary']['adr_index_count']} / {report['summary']['expected_adr_count']}",
        f"- Findings: {report['summary']['finding_count']}",
        f"- Errors: {report['summary']['error_count']}",
        "",
        "## Findings",
        "",
    ]
    if report["findings"]:
        for item in report["findings"]:
            lines.append(
                f"- **{item['kind']} / {item.get('record_id', '')}** — {item['message']}"
            )
    else:
        lines.append("- No mismatches found.")
    lines.extend([
        "",
        "## Authority boundary",
        "",
        "This is a read-only source reconciliation. It does not modify approvals, source files, Notion records, merge state, deployment or credentials.",
        "",
    ])
    (output_dir / "decision-reconciliation.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hsmart-root", type=Path, required=True)
    parser.add_argument(
        "--hso-root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--registry", type=Path, default=None)
    parser.add_argument(
        "--report-dir", type=Path, default=Path("reports/decision-reconciliation")
    )
    parser.add_argument(
        "--allow-drift",
        action="store_true",
        help="Write a non-MATCH report but exit zero. Diagnostic use only.",
    )
    args = parser.parse_args()
    registry_path = args.registry or (
        args.hso_root / "docs/governance/decision-registry.json"
    )
    try:
        report = reconcile(
            args.hsmart_root.resolve(), registry_path.resolve(), args.hso_root.resolve()
        )
    except ReconciliationError as exc:
        print(f"RECONCILIATION_ERROR: {exc}", file=sys.stderr)
        return 2
    write_reports(report, args.report_dir)
    print(
        json.dumps(
            {
                "reconciliation_status": report["reconciliation_status"],
                "finding_count": report["summary"]["finding_count"],
                "error_count": report["summary"]["error_count"],
                "hsmart_commit_sha": report["hsmart"]["commit_sha"],
                "hso_commit_sha": report["hso"]["commit_sha"],
                "report_dir": str(args.report_dir),
            },
            indent=2,
        )
    )
    if report["reconciliation_status"] != "MATCH" and not args.allow_drift:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
