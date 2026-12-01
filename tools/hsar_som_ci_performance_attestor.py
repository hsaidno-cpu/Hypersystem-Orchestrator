#!/usr/bin/env python3
"""Generate signed performance evidence from exact-commit GitHub CI results and independent package checks.

The static evaluator proves package integrity only. It is not a behavioural or host-invocation test
for the plugin's advertised skills.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.hsar_som_assurance import (
    AssuranceError, canonical, digest, load_policy, load_trusted_keys,
    parse_time, sign_attestation, verify_attestation, wilson_lower_bound
)
from tools.hsar_som_github_api import GitHubAPI, GitHubAPIError
from tools.hsar_som_source_attestation_collector import (
    DEFAULT_MANIFEST, GIT_TREE_DIGEST_ALGORITHM, git_tree_entries,
    package_tree_digest, read_json_pointer, validate_source_manifest
)

EVALUATOR_ID = "hsar-som-independent-performance-evaluator"
EVALUATOR_VERSION = "1.0.0"
EVALUATION_PROFILE = "source-package-integrity-v1"


class PerformanceEvaluationError(ValueError):
    pass


def iso_time(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def git_blob_sha(raw: bytes) -> str:
    header = f"blob {len(raw)}\0".encode("ascii")
    return hashlib.sha1(header + raw).hexdigest()


def parse_test_results(log_text: str, job_conclusion: str) -> dict[str, Any] | None:
    """Parse real unittest/pytest summaries. No summary means no test evidence."""
    unittest_runs = re.findall(r"Ran\s+(\d+)\s+tests?\s+in\s+[0-9.]+s", log_text)
    pytest_matches = list(re.finditer(
        r"=+\s*((?:\d+\s+passed|\d+\s+failed|\d+\s+error[s]?|\d+\s+skipped|\d+\s+deselected)"
        r"(?:\s*,\s*\d+\s+(?:passed|failed|error[s]?|skipped|deselected))*)\s+in\s+[0-9.]+s\s+=+",
        log_text, flags=re.IGNORECASE
    ))
    if unittest_runs:
        total_tests = sum(int(x) for x in unittest_runs)
        failures = 0
        errors = 0
        skipped = 0
        failed_summaries = re.findall(r"FAILED\s*\(([^)]*)\)", log_text, flags=re.IGNORECASE)
        passed_skips = re.findall(r"OK\s*\(skipped=(\d+)\)", log_text, flags=re.IGNORECASE)
        skipped += sum(int(value) for value in passed_skips)
        for summary in failed_summaries:
            failures += sum(int(x) for x in re.findall(r"failures=(\d+)", summary))
            errors += sum(int(x) for x in re.findall(r"errors=(\d+)", summary))
            skipped += sum(int(x) for x in re.findall(r"skipped=(\d+)", summary))
        sample_size = max(0, total_tests - skipped)
        success_count = max(0, sample_size - failures - errors)
        if failures or errors:
            outcome = "FAIL"
        elif job_conclusion == "success":
            outcome = "PASS"
        else:
            outcome = "INCONCLUSIVE"
        return {
            "runner": "unittest",
            "sample_size": sample_size,
            "success_count": success_count,
            "failed_count": failures + errors,
            "skipped_count": skipped,
            "outcome": outcome
        }

    if pytest_matches:
        totals = {"passed": 0, "failed": 0, "error": 0, "skipped": 0, "deselected": 0}
        for match in pytest_matches:
            for count, label in re.findall(r"(\d+)\s+(passed|failed|errors?|skipped|deselected)", match.group(1), flags=re.IGNORECASE):
                normalized = "error" if label.lower().startswith("error") else label.lower()
                totals[normalized] += int(count)
        sample_size = totals["passed"] + totals["failed"] + totals["error"]
        if sample_size <= 0:
            return None
        success_count = totals["passed"]
        failed_count = totals["failed"] + totals["error"]
        if failed_count:
            outcome = "FAIL"
        elif job_conclusion == "success" and success_count > 0:
            outcome = "PASS"
        else:
            outcome = "INCONCLUSIVE"
        return {
            "runner": "pytest",
            "sample_size": sample_size,
            "success_count": min(success_count, sample_size),
            "failed_count": failed_count,
            "skipped_count": totals["skipped"],
            "outcome": outcome
        }

    # Node/Vitest/Jest output is accepted only when a numeric test count is explicit.
    node_match = re.search(
        r"Tests?\s+((?:\d+\s+(?:passed|failed|skipped|todo|pending)\s*[|,]?\s*)+)",
        log_text, flags=re.IGNORECASE
    )
    if node_match:
        totals = {"passed": 0, "failed": 0, "skipped": 0}
        for count, label in re.findall(r"(\d+)\s+(passed|failed|skipped|todo|pending)", node_match.group(1), flags=re.IGNORECASE):
            normalized = "skipped" if label.lower() in {"skipped", "todo", "pending"} else label.lower()
            totals[normalized] += int(count)
        sample_size = totals["passed"] + totals["failed"] + totals["skipped"]
        if sample_size:
            failed_count = totals["failed"]
            outcome = "FAIL" if failed_count else ("PASS" if job_conclusion == "success" and totals["passed"] else "INCONCLUSIVE")
            return {
                "runner": "node-test-summary",
                "sample_size": sample_size,
                "success_count": totals["passed"],
                "failed_count": failed_count,
                "skipped_count": totals["skipped"],
                "outcome": outcome
            }
    return None


def _fetch_tree_snapshot(api: GitHubAPI, entry: dict[str, Any], binding: dict[str, Any],
                         maximum_files: int = 20000) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    repo = entry["canonical_repository"]
    remote = api.get_json(f"/repos/{repo}")
    if (remote.get("full_name", "").casefold() != repo.casefold()
            or remote.get("node_id") != binding["repository_node_id"]
            or bool(remote.get("private")) != (entry["visibility"] == "private")
            or remote.get("archived") or remote.get("disabled")):
        raise PerformanceEvaluationError("STATIC_EVALUATOR_REMOTE_IDENTITY_MISMATCH")
    commit = api.get_json(f"/repos/{repo}/commits/{binding['commit_sha']}")
    if commit.get("sha") != binding["commit_sha"]:
        raise PerformanceEvaluationError("STATIC_EVALUATOR_COMMIT_MISMATCH")
    tree_sha = commit.get("commit", {}).get("tree", {}).get("sha")
    if tree_sha != binding["commit_tree_sha"]:
        raise PerformanceEvaluationError("STATIC_EVALUATOR_TREE_SHA_MISMATCH")
    tree = api.get_json(f"/repos/{repo}/git/trees/{tree_sha}?recursive=1")
    entries = git_tree_entries(tree, int(maximum_files))
    if package_tree_digest(entries) != binding["package_digest"]:
        raise PerformanceEvaluationError("STATIC_EVALUATOR_PACKAGE_DIGEST_MISMATCH")
    return commit, entries


def _read_verified_blob(api: GitHubAPI, repository: str, item: dict[str, Any],
                        maximum_bytes: int) -> bytes:
    size = item.get("size")
    if not isinstance(size, int) or size < 0 or size > maximum_bytes:
        raise PerformanceEvaluationError("SOURCE_BLOB_SIZE_OUT_OF_POLICY")
    raw = api.get_blob(repository, item["sha"])
    if len(raw) != size or git_blob_sha(raw) != item["sha"]:
        raise PerformanceEvaluationError("SOURCE_BLOB_CONTENT_SHA_MISMATCH")
    return raw


def _evidence_record(source: dict[str, Any], entry: dict[str, Any], evaluation: dict[str, Any],
                     evidence_type: str, outcome: str, observed_at: datetime,
                     expires_days: int, key_id: str, trusted_keys: dict[str, Any],
                     metadata: dict[str, Any]) -> dict[str, Any]:
    binding = source["source_binding"]
    source_digest = source["source_binding_digest"]
    payload = {
        "evidence_id": evaluation["evidence_id"],
        "component_id": entry["component_id"],
        "capability_id": "source.package_integrity",
        "evidence_type": evidence_type,
        "outcome": outcome,
        "observed_at": iso_time(observed_at),
        "expires_at": iso_time(observed_at + timedelta(days=expires_days)),
        "source_binding": binding,
        "source_binding_digest": source_digest,
        "evaluation": {
            "run_id": evaluation["run_id"],
            "suite_id": evaluation["suite_id"],
            "evaluator_id": evaluation["evaluator_id"],
            "evaluator_version": evaluation["evaluator_version"],
            "evaluation_profile": EVALUATION_PROFILE,
            "dataset_digest": evaluation["dataset_digest"],
            "sample_size": evaluation["sample_size"],
            "success_count": evaluation["success_count"]
        },
        "evaluation_attestation": metadata
    }
    return sign_attestation(payload, key_id, trusted_keys)


def evaluate_static_package(api: GitHubAPI, entry: dict[str, Any], source: dict[str, Any],
                            manifest: dict[str, Any], trusted_keys: dict[str, Any],
                            now: datetime) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    source_record = source.get("evidence_record")
    policy = load_policy()
    valid, reason = verify_attestation(source_record or {}, trusted_keys, now, policy)
    if not valid:
        return None, {"status": "SOURCE_ATTESTATION_NOT_VERIFIABLE", "reason": reason}
    try:
        _, entries = _fetch_tree_snapshot(
            api, entry, source["source_binding"],
            int(manifest["policy"].get("maximum_source_files", 20000))
        )
        repo = entry["canonical_repository"]
        by_path = {item["path"]: item for item in entries}
        checks: list[tuple[str, bool, str]] = []
        binding = source["source_binding"]

        checks.append(("remote_repository_identity", True, "canonical repository and node ID match"))
        checks.append(("exact_commit_and_tree", True, "pinned commit and commit tree match"))
        checks.append(("full_tree_package_digest", True, "complete Git tree digest matches"))
        checks.append(("manifest_path_present", entry["package_manifest_path"] in by_path, "package manifest path exists"))
        checks.append(("readme_path_present", entry["readme_path"] in by_path, "README path exists"))

        manifest_entry = by_path.get(entry["package_manifest_path"])
        readme_entry = by_path.get(entry["readme_path"])
        max_blob = int(manifest["policy"].get("maximum_source_blob_bytes", 10485760))
        if manifest_entry:
            raw = _read_verified_blob(api, repo, manifest_entry, max_blob)
            document = json.loads(raw.decode("utf-8"))
            actual_version = read_json_pointer(document, entry["package_version_key"])
            checks.append(("package_manifest_blob_and_version", str(actual_version) == binding["package_version"],
                           "manifest blob SHA and version match signed binding"))
        if readme_entry:
            raw = _read_verified_blob(api, repo, readme_entry, max_blob)
            text = raw.decode("utf-8")
            checks.append(("readme_blob_and_heading", bool(text.strip()) and bool(re.search(r"(?m)^\s*#\s+\S", text)),
                           "README blob integrity and Markdown heading"))

        skill_paths = [
            item for item in entries if item["type"] == "blob" and item["path"].endswith("/SKILL.md")
            and any(item["path"].startswith(root.rstrip("/") + "/") for root in entry["skill_roots"])
        ]
        if not skill_paths:
            checks.append(("skill_entrypoints_exist", False, "no SKILL.md file found under declared skill roots"))
        else:
            for item in skill_paths:
                try:
                    raw = _read_verified_blob(api, repo, item, max_blob)
                    text = raw.decode("utf-8")
                    ok = bool(text.strip()) and bool(re.search(r"(?m)^\s*#\s+\S", text))
                    checks.append((f"skill:{item['path']}", ok, "blob verified; non-empty UTF-8 Markdown with heading" if ok else "skill entrypoint content failed structural checks"))
                except (UnicodeDecodeError, GitHubAPIError, PerformanceEvaluationError):
                    checks.append((f"skill:{item['path']}", False, "skill blob could not pass integrity/encoding checks"))

        sample_size = len(checks)
        success_count = sum(1 for _, ok, _ in checks if ok)
        outcome = "PASS" if success_count == sample_size and sample_size >= 1 else "FAIL"
        binding_digest = source["source_binding_digest"]
        dataset_digest = digest({
            "profile": EVALUATION_PROFILE,
            "source_binding_digest": binding_digest,
            "check_results": [{"check": name, "passed": passed} for name, passed, _ in checks]
        })
        key_id = manifest["static_evaluator"]["key_id"]
        result = {
            "evidence_id": f"HSAR-SOM-STATIC-{entry['repository_id']}-{binding['commit_sha'][:12]}",
            "run_id": f"hsar-static-{entry['repository_id']}-{binding['commit_sha'][:12]}",
            "suite_id": manifest["static_evaluator"]["suite_id"],
            "evaluator_id": manifest["static_evaluator"]["evaluator_id"],
            "evaluator_version": manifest["static_evaluator"]["evaluator_version"],
            "dataset_digest": dataset_digest,
            "sample_size": sample_size,
            "success_count": success_count
        }
        record = _evidence_record(
            source, entry, result, "package_integrity_test", outcome, now,
            int(manifest["policy"].get("performance_evidence_ttl_days", 30)),
            key_id, trusted_keys,
            {
                "evaluator_kind": "independent_static_package_evaluator",
                "check_results": [{"check": name, "passed": passed, "detail": detail[:300]}
                                  for name, passed, detail in checks]
            }
        )
        return record, {
            "status": "EVALUATED",
            "outcome": outcome,
            "sample_size": sample_size,
            "success_count": success_count,
            "evaluator_id": result["evaluator_id"],
            "evaluator_key_id": key_id
        }
    except (GitHubAPIError, PerformanceEvaluationError, UnicodeDecodeError, json.JSONDecodeError,
            KeyError, TypeError, AssuranceError, ValueError) as exc:
        return None, {"status": "STATIC_EVALUATION_BLOCKED", "reason": str(exc)[:400]}


def collect_ci_evidence(api: GitHubAPI, entry: dict[str, Any], source: dict[str, Any],
                        manifest: dict[str, Any], trusted_keys: dict[str, Any],
                        now: datetime) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records, results = [], []
    repo = entry["canonical_repository"]
    pinned_sha = source["source_binding"]["commit_sha"]
    if not entry.get("ci_check_names"):
        return records, [{"status": "NO_REGISTERED_SOURCE_CI_CHECKS"}]
    try:
        check_list = api.get_json(f"/repos/{repo}/commits/{pinned_sha}/check-runs?per_page=100")
    except GitHubAPIError as exc:
        return records, [{"status": "CI_CHECKS_UNAVAILABLE", "reason": str(exc)}]
    check_runs = check_list.get("check_runs", [])
    for check_name in entry["ci_check_names"]:
        matches = [
            item for item in check_runs
            if item.get("name") == check_name
            and (item.get("head_sha") or item.get("check_suite", {}).get("head_sha")) == pinned_sha
            and item.get("app", {}).get("slug") == "github-actions"
        ]
        if not matches:
            results.append({"check_name": check_name, "status": "NO_EXACT_SHA_CHECK_RUN"})
            continue
        matches.sort(key=lambda x: x.get("completed_at") or "", reverse=True)
        check = matches[0]
        if check.get("status") != "completed" or not check.get("completed_at"):
            results.append({"check_name": check_name, "status": "CHECK_NOT_COMPLETED"})
            continue
        try:
            logs = api.get_job_logs(repo, int(check["id"]))
        except (GitHubAPIError, KeyError, ValueError) as exc:
            results.append({"check_name": check_name, "status": "CHECK_LOG_UNAVAILABLE", "reason": str(exc)})
            continue
        parsed = parse_test_results(logs, str(check.get("conclusion", "")))
        if parsed is None:
            results.append({
                "check_name": check_name, "status": "NO_PARSABLE_TEST_SUMMARY",
                "check_conclusion": check.get("conclusion"), "check_run_id": check.get("id")
            })
            continue

        observed_at = parse_time(check["completed_at"])
        evaluator_id = f"{manifest['upstream_ci_evaluator']['evaluator_id_prefix']}.{entry['repository_id']}.{re.sub(r'[^a-z0-9]+', '-', check_name.lower()).strip('-')}"
        key_id = manifest["upstream_ci_evaluator"]["key_id"]
        log_sha = hashlib.sha256(logs.encode("utf-8")).hexdigest()
        check_suite_id = (check.get("check_suite") or {}).get("id")
        dataset_digest = digest({
            "source_binding_digest": source["source_binding_digest"],
            "check_run_id": check["id"],
            "check_suite_id": check_suite_id,
            "log_sha256": log_sha,
            "suite_id": f"{entry['repository_id']}:{check_name}"
        })
        evaluation = {
            "evidence_id": f"HSAR-SOM-CI-{entry['repository_id']}-{check['id']}",
            "run_id": f"github-check-run-{check['id']}",
            "suite_id": f"{entry['repository_id']}:{check_name}",
            "evaluator_id": evaluator_id,
            "evaluator_version": manifest["upstream_ci_evaluator"]["evaluator_version"],
            "dataset_digest": dataset_digest,
            "sample_size": parsed["sample_size"],
            "success_count": parsed["success_count"]
        }
        metadata = {
            "evaluator_kind": "verified_github_actions_check_run",
            "repository": repo,
            "check_run_id": check["id"],
            "check_suite_id": check_suite_id,
            "check_name": check_name,
            "check_app_slug": check.get("app", {}).get("slug"),
            "head_sha": check.get("head_sha") or (check.get("check_suite") or {}).get("head_sha"),
            "job_conclusion": check.get("conclusion"),
            "details_url": check.get("details_url"),
            "log_sha256": log_sha,
            "test_runner": parsed["runner"],
            "failed_count": parsed["failed_count"],
            "skipped_count": parsed["skipped_count"]
        }
        record = _evidence_record(
            source, entry, evaluation, "unit_test", parsed["outcome"], observed_at,
            int(manifest["policy"].get("performance_evidence_ttl_days", 30)),
            key_id, trusted_keys, metadata
        )
        records.append(record)
        results.append({
            "check_name": check_name,
            "status": "ATTESTED_TEST_RESULT",
            "outcome": parsed["outcome"],
            "sample_size": parsed["sample_size"],
            "success_count": parsed["success_count"],
            "evaluator_id": evaluator_id,
            "evaluator_key_id": key_id,
            "check_run_id": check["id"],
            "log_sha256": log_sha
        })
    return records, results


def summarize_component(component_id: str, source_verified: bool,
                        records: list[dict[str, Any]], policy: dict[str, Any]) -> dict[str, Any]:
    performance = [
        x for x in records
        if x["component_id"] == component_id and x["capability_id"] == "source.package_integrity"
        and x["outcome"] in {"PASS", "FAIL"}
    ]
    evaluator_ids = {x["evaluation"]["evaluator_id"] for x in performance}
    key_ids = {x["key_id"] for x in performance}
    runs = {x["evaluation"]["run_id"] for x in performance}
    samples = sum(x["evaluation"]["sample_size"] for x in performance)
    successes = sum(x["evaluation"]["success_count"] for x in performance)
    lower = wilson_lower_bound(successes, samples)
    failed = any(x["outcome"] == "FAIL" for x in performance)
    ready = (
        source_verified and not failed
        and len(runs) >= int(policy["minimum_independent_runs"])
        and len(evaluator_ids) >= int(policy["minimum_independent_evaluators"])
        and len(key_ids) >= int(policy["minimum_independent_evaluator_keys"])
        and samples >= int(policy["minimum_evaluation_samples"])
        and lower >= float(policy["minimum_wilson_lower_bound"])
    )
    return {
        "component_id": component_id,
        "capability_id": "source.package_integrity",
        "assurance_projection": "CAPABILITY_PERFORMANCE_VALIDATED" if ready else
                                "CAPABILITY_EVIDENCE_VERIFIED" if source_verified else "CAPABILITY_CLAIMED",
        "evaluator_count": len(evaluator_ids),
        "evaluator_key_count": len(key_ids),
        "run_count": len(runs),
        "sample_count": samples,
        "success_count": successes,
        "wilson_lower_bound_95": round(lower, 6) if samples else None,
        "failed_evaluation_present": failed,
        "reason": None if ready else "INSUFFICIENT_OR_FAILED_INDEPENDENT_TEST_EVIDENCE"
    }


def evaluate(source_receipt: dict[str, Any], manifest: dict[str, Any],
             api: GitHubAPI | None = None, trusted_keys: dict[str, Any] | None = None,
             now: datetime | None = None) -> dict[str, Any]:
    validate_source_manifest(manifest)
    api = api or GitHubAPI()
    trusted_keys = trusted_keys if trusted_keys is not None else load_trusted_keys()
    now = now or datetime.now(timezone.utc)
    policy = load_policy()
    records: list[dict[str, Any]] = []
    report = []
    source_by_repo = {x["repository_id"]: x for x in source_receipt.get("repositories", [])}
    for entry in manifest["sources"]:
        source = source_by_repo.get(entry["repository_id"])
        if not source or source.get("status") != "SOURCE_ATTESTED":
            report.append({
                "repository_id": entry["repository_id"],
                "component_id": entry["component_id"],
                "status": "BLOCKED_NO_SOURCE_ATTESTATION"
            })
            continue
        static_record, static_result = evaluate_static_package(
            api, entry, source, manifest, trusted_keys, now
        )
        if static_record:
            records.append(static_record)
        ci_records, ci_results = collect_ci_evidence(
            api, entry, source, manifest, trusted_keys, now
        )
        records.extend(ci_records)
        summary = summarize_component(
            entry["component_id"], True, records, policy
        )
        report.append({
            "repository_id": entry["repository_id"],
            "component_id": entry["component_id"],
            "static_evaluator": static_result,
            "source_ci_checks": ci_results,
            **summary
        })
    return {
        "schema_version": "1.0.0",
        "evaluator_id": EVALUATOR_ID,
        "evaluator_version": EVALUATOR_VERSION,
        "evaluation_profile": EVALUATION_PROFILE,
        "evaluated_at": iso_time(now),
        "source_manifest_digest": source_receipt.get("manifest_digest"),
        "source_receipt_digest": digest({
            "manifest_digest": source_receipt.get("manifest_digest"),
            "evidence_ids": sorted(x.get("evidence_id", "") for x in source_receipt.get("evidence_records", []))
        }),
        "repository_count": len(report),
        "performance_attestation_count": len(records),
        "repositories": report,
        "evidence_records": records
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--source-receipt", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        source_receipt = json.loads(args.source_receipt.read_text(encoding="utf-8"))
        result = evaluate(source_receipt, manifest)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, AssuranceError, PerformanceEvaluationError, ValueError) as exc:
        print(f"HSAR-SOM-PERFORMANCE-EVALUATOR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "evaluator_id": result["evaluator_id"],
        "repository_count": result["repository_count"],
        "performance_attestation_count": result["performance_attestation_count"],
        "output": str(args.output)
    }, indent=2))
    return 0 if args.allow_partial or result["performance_attestation_count"] > 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
