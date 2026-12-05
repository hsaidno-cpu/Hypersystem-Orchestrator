#!/usr/bin/env python3
"""Validate the HSAR ECC 484-capability static intake and governance invariants."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def record_id(row: dict[str, Any]) -> str | None:
    return row.get("capability_id") or row.get("id")


def source_path(row: dict[str, Any]) -> str | None:
    return row.get("source_path") or row.get("path")


def expected_sha(row: dict[str, Any]) -> str | None:
    return (
        row.get("source_git_blob_sha")
        or row.get("source_blob_sha")
        or row.get("blob_sha")
    )


def actual_sha(row: dict[str, Any]) -> str | None:
    return (
        row.get("fetched_blob_sha")
        or row.get("github_api_sha")
        or row.get("blob_sha_returned")
        or row.get("github_api_sha")
    )


def is_sha_verified(row: dict[str, Any]) -> bool:
    explicit = row.get("blob_sha_verified")
    if explicit is True:
        return True
    explicit = row.get("source_sha_verified_against_pinned_tree")
    if explicit is True:
        return True
    expected, actual = expected_sha(row), actual_sha(row)
    # A record fetched directly by immutable blob ID may only expose the ID.
    return bool(expected and actual and expected == actual)


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    base = root / "catalog" / "hsar-ecc-review-batches"
    manifest_path = base / "manifest.json"
    if not manifest_path.exists():
        return [f"Missing manifest: {manifest_path}"]

    manifest = load_json(manifest_path)
    shard_plan = manifest["shard_plan"]
    expected_shards = int(shard_plan["expected_shards"])
    expected_rows = shard_plan["expected_rows_by_shard"]
    expected_total = int(shard_plan["expected_total_rows"])
    source_commit = manifest["source"]["commit"]

    files = sorted(base.glob("batch-[0-9][0-9][0-9].json"))
    expected_names = {
        f"batch-{n:03d}.json" for n in range(1, expected_shards + 1)
    }
    actual_names = {p.name for p in files}
    for missing in sorted(expected_names - actual_names):
        errors.append(f"Missing shard: {missing}")
    for unexpected in sorted(actual_names - expected_names):
        errors.append(f"Unexpected shard: {unexpected}")
    if len(files) != expected_shards:
        errors.append(f"Expected {expected_shards} shard files, found {len(files)}")

    seen: dict[str, str] = {}
    total = 0
    for path in files:
        match = re.fullmatch(r"batch-(\d{3})\.json", path.name)
        assert match is not None
        batch_no = match.group(1)
        try:
            batch = load_json(path)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{path.name}: invalid JSON: {exc}")
            continue

        rows = batch.get("records")
        if not isinstance(rows, list):
            errors.append(f"{path.name}: records must be an array")
            continue
        total += len(rows)
        if len(rows) != int(expected_rows.get(batch_no, -1)):
            errors.append(
                f"{path.name}: expected {expected_rows.get(batch_no)} rows, "
                f"found {len(rows)}"
            )

        for row in rows:
            if not isinstance(row, dict):
                errors.append(f"{path.name}: non-object record")
                continue
            cid = record_id(row)
            if not cid:
                errors.append(f"{path.name}: record without capability_id")
            elif cid in seen:
                errors.append(f"Duplicate capability ID {cid}: {seen[cid]} and {path.name}")
            else:
                seen[cid] = path.name

            path_value = source_path(row)
            if not path_value:
                errors.append(f"{path.name}: {cid or '<unknown>'} missing source path")
            if row.get("source_commit") != source_commit:
                errors.append(f"{path.name}: {cid or '<unknown>'} source commit mismatch")
            if not expected_sha(row):
                errors.append(f"{path.name}: {cid or '<unknown>'} missing source blob SHA")
            if not is_sha_verified(row):
                errors.append(f"{path.name}: {cid or '<unknown>'} source SHA not verified")

            adoption = row.get("adoption") or {}
            activation = adoption.get("activation")
            if activation != "DENY_BY_DEFAULT":
                errors.append(
                    f"{path.name}: {cid or '<unknown>'} activation must be DENY_BY_DEFAULT"
                )
            retained = (
                adoption.get("catalogue_state")
                or adoption.get("catalogue")
                or adoption.get("catalogue_state")
            )
            if retained not in {"RETAINED_OPEN_WORLD", "RETAINED_OPEN_WORLD"}:
                errors.append(
                    f"{path.name}: {cid or '<unknown>'} not retained in open-world catalogue"
                )

    if total != expected_total:
        errors.append(f"Expected {expected_total} records, found {total}")
    if len(seen) != expected_total:
        errors.append(f"Expected {expected_total} unique IDs, found {len(seen)}")

    controls = manifest.get("controls", {})
    forbidden = {
        "runtime_changes": False,
        "policy_changes": False,
        "credentials_changed": False,
        "auto_adoption_enabled": False,
        "main_merge": False,
        "deployment": False,
    }
    for key, required in forbidden.items():
        if controls.get(key) is not required:
            errors.append(f"Governance invariant failed: {key} must be {required}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors = validate(args.root.resolve())
    if errors:
        print(f"FAIL: {len(errors)} validation issue(s)")
        for issue in errors:
            print(f"- {issue}")
        return 1
    print("PASS: 49 shards, 484 unique source-pinned records, deny-by-default preserved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
