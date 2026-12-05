#!/usr/bin/env python3
"""Read-only consistency validator for the HSAR ECC intake artifacts.

This utility validates catalogue/evidence consistency only. It does not install,
invoke, execute, approve, or activate any ECC capability.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

SOURCE_COMMIT = "4adeee6732a12d1540f49a4d50a38ce8c97f9a53"
EXPECTED_COUNTS = {"skill": 315, "agent": 71, "command": 98}
CATALOGUE_COUNT = 484

FILES = {
    "inventory": "catalog/hsar-ecc-capability-inventory.json",
    "dependencies": "catalog/hsar-ecc-dependency-graph.json",
    "overlap": "catalog/hsar-ecc-hso-overlap-analysis.json",
    "hosts": "catalog/hsar-ecc-host-compatibility.json",
    "benchmark": "catalog/hsar-ecc-static-benchmark.json",
    "decisions": "catalog/hsar-ecc-adoption-decisions.json",
}


def read_json(root: Path, relative: str) -> dict[str, Any]:
    path = root / relative
    if not path.is_file():
        raise ValueError(f"Missing artifact: {relative}")
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {relative}")
    return value


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate(root: Path) -> dict[str, Any]:
    docs = {key: read_json(root, path) for key, path in FILES.items()}
    inventory = docs["inventory"]
    records = inventory.get("records", [])
    require(inventory.get("source", {}).get("commit") == SOURCE_COMMIT,
            "Inventory source commit does not match the pinned ECC commit.")
    require(len(records) == CATALOGUE_COUNT,
            f"Inventory must contain {CATALOGUE_COUNT} records; got {len(records)}.")

    ids = [r.get("capability_id") for r in records]
    paths = [r.get("source_path") for r in records]
    require(None not in ids and len(set(ids)) == len(ids),
            "Capability IDs must be present and unique.")
    require(None not in paths and len(set(paths)) == len(paths),
            "Source paths must be present and unique.")

    counts: dict[str, int] = {}
    for record in records:
        counts[record.get("type", "unknown")] = counts.get(record.get("type", "unknown"), 0) + 1
        require(record.get("source_commit") == SOURCE_COMMIT,
                f"Wrong source commit for {record.get('capability_id')}.")
        require(bool(record.get("source_git_blob_sha")),
                f"Missing Git blob SHA for {record.get('capability_id')}.")
        require(record.get("intake_disposition") == "RETAIN_IN_OPEN_WORLD_KNOWLEDGE_CATALOGUE",
                f"Unexpected catalogue disposition for {record.get('capability_id')}.")
        require(record.get("activation_status") == "NOT_AUTHORIZED",
                f"Unexpected activation status for {record.get('capability_id')}.")
    require(counts == EXPECTED_COUNTS, f"Unexpected inventory type counts: {counts}")

    id_set = set(ids)
    for key in ("dependencies", "overlap", "hosts", "decisions"):
        rows = (docs[key].get("records") or docs[key].get("per_capability")
                or docs[key].get("decisions"))
        require(isinstance(rows, list), f"{key} artifact has no per-capability rows.")
        row_ids = [r.get("capability_id") for r in rows]
        require(len(row_ids) == CATALOGUE_COUNT and set(row_ids) == id_set,
                f"{key} artifact does not match the 484 inventory IDs exactly.")

    dependencies = docs["dependencies"]
    dep_rows = dependencies["records"]
    require(dependencies.get("source_commit") == SOURCE_COMMIT,
            "Dependency graph source commit mismatch.")
    require(all(
        dep.get("exists") is False or bool(dep.get("resolved_path"))
        for row in dep_rows for dep in row.get("file_dependencies", [])
    ), "Resolved dependency path is missing its target.")
    require(dependencies.get("summary", {}).get("capability_invocation_edges") == sum(
        row.get("counts", {}).get("capability_edges", 0) for row in dep_rows
    ), "Capability invocation edge total does not reconcile.")

    overlap = docs["overlap"]
    require(overlap.get("source_commit") == SOURCE_COMMIT,
            "Overlap analysis source commit mismatch.")
    overlap_counts: dict[str, int] = {}
    for row in overlap["records"]:
        label = row.get("overlap_class")
        overlap_counts[label] = overlap_counts.get(label, 0) + 1
    require(sum(overlap_counts.values()) == CATALOGUE_COUNT,
            "Overlap classes do not cover all inventory records.")

    hosts = docs["hosts"]
    require(hosts.get("source_commit") == SOURCE_COMMIT,
            "Host compatibility source commit mismatch.")
    require(len(hosts.get("ecc_host_matrix", [])) >= 10,
            "Host compatibility matrix is unexpectedly small.")
    require(all(row.get("host_acceptance") == "NOT_TESTED"
                for row in hosts["per_capability"]),
            "A capability is incorrectly marked as host accepted.")
    require(all(row.get("host_activation_test") == "NOT_RUN"
                and row.get("runtime_execution_test") == "NOT_RUN"
                for row in hosts.get("hso_adapter_status", [])),
            "Host activation/runtime tests must remain NOT_RUN in this intake.")

    benchmark = docs["benchmark"]
    require(benchmark.get("execution_status") ==
            "NO_CODE_EXECUTED_NO_HOST_INVOCATION_NO_RUNTIME_BENCHMARK",
            "Benchmark execution status must remain documentary/static.")
    weights = benchmark.get("weights", {})
    require(abs(sum(weights.values()) - 1.0) < 1e-9,
            "Benchmark weights must sum to 1.0.")
    require(len(benchmark.get("shortlist", [])) == 12,
            "Expected 12 manually reviewed benchmark candidates.")

    decisions = docs["decisions"]
    require(decisions.get("source_commit") == SOURCE_COMMIT,
            "Adoption decision source commit mismatch.")
    decision_rows = decisions["decisions"]
    require(all(r.get("disposition") == "RETAIN_IN_OPEN_WORLD_KNOWLEDGE_CATALOGUE"
                for r in decision_rows),
            "A decision must not remove a source record from the knowledge catalogue.")
    require(all(r.get("activation_status") == "NOT_AUTHORIZED"
                for r in decision_rows),
            "An adoption recommendation must not silently authorize activation.")
    require(decisions.get("summary", {}).get("activation_authorized") == 0,
            "Activation count must remain zero.")

    return {
        "status": "PASS",
        "inventory_records": len(records),
        "inventory_type_counts": counts,
        "overlap_counts": overlap_counts,
        "host_matrix_rows": len(hosts.get("ecc_host_matrix", [])),
        "benchmark_candidates": len(benchmark.get("shortlist", [])),
        "activation_authorized": 0,
        "validation_scope": "STATIC_ARTIFACT_CONSISTENCY_ONLY",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="HSO repository root (default: parent of tools/).")
    args = parser.parse_args()
    try:
        result = validate(args.root.resolve())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
