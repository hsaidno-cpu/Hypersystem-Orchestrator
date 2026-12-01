#!/usr/bin/env python3
"""Collect signed, exact-commit source attestations from canonical GitHub repositories."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import PurePosixPath
from pathlib import Path
from typing import Any
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.hsar_som_assurance import AssuranceError, canonical, digest, load_trusted_keys, sign_attestation
from tools.hsar_som_github_api import GitHubAPI, GitHubAPIError

DEFAULT_MANIFEST = ROOT / "catalog" / "hsar-som-source-attestation-manifest.json"
COLLECTOR_ID = "hsar-som-canonical-source-attestation-collector"
COLLECTOR_VERSION = "1.0.0"
GIT_TREE_DIGEST_ALGORITHM = "HSAR-GIT-TREE-SHA256-V1"


class SourceCollectionError(ValueError):
    pass


def utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def git_tree_entries(tree: dict[str, Any], maximum_files: int) -> list[dict[str, Any]]:
    if tree.get("truncated") is True:
        raise SourceCollectionError("REMOTE_TREE_TRUNCATED")
    raw_entries = tree.get("tree")
    if not isinstance(raw_entries, list):
        raise SourceCollectionError("REMOTE_TREE_MISSING_ENTRIES")
    entries = []
    for item in raw_entries:
        if item.get("type") not in {"blob", "commit"}:
            continue
        path = item.get("path")
        sha = item.get("sha")
        mode = item.get("mode")
        if not isinstance(path, str) or not isinstance(sha, str) or not isinstance(mode, str):
            raise SourceCollectionError("REMOTE_TREE_ENTRY_MALFORMED")
        normalized = PurePosixPath(path)
        if normalized.is_absolute() or ".." in normalized.parts or "\\" in path:
            raise SourceCollectionError("REMOTE_TREE_PATH_UNSAFE")
        entries.append({
            "path": path,
            "mode": mode,
            "type": item["type"],
            "sha": sha,
            "size": item.get("size")
        })
        if len(entries) > maximum_files:
            raise SourceCollectionError("REMOTE_TREE_FILE_LIMIT_EXCEEDED")
    return sorted(entries, key=lambda x: x["path"])


def package_tree_digest(entries: list[dict[str, Any]]) -> str:
    return hashlib.sha256(canonical(entries).encode("utf-8")).hexdigest()


def read_json_pointer(value: Any, pointer: str) -> Any:
    current = value
    for part in pointer.split("."):
        if not part:
            raise SourceCollectionError("PACKAGE_VERSION_KEY_INVALID")
        if not isinstance(current, dict) or part not in current:
            raise SourceCollectionError("PACKAGE_VERSION_FIELD_MISSING")
        current = current[part]
    return current


def validate_source_manifest(manifest: dict[str, Any]) -> None:
    required = {"schema_version", "source_capability_id", "source_signing_key_id", "policy", "sources"}
    if not required.issubset(manifest) or manifest.get("schema_version") != "1.0.0":
        raise SourceCollectionError("SOURCE_ATTESTATION_MANIFEST_INVALID")
    seen = set()
    for item in manifest["sources"]:
        required_fields = {
            "repository_id", "component_id", "canonical_repository", "repository_node_id",
            "visibility", "pinned_commit", "package_version", "package_manifest_path",
            "package_version_key", "readme_path", "skill_roots", "ci_check_names"
        }
        if not required_fields.issubset(item):
            raise SourceCollectionError("SOURCE_ATTESTATION_ENTRY_INCOMPLETE")
        if item["repository_id"] in seen:
            raise SourceCollectionError("DUPLICATE_SOURCE_REPOSITORY_ID")
        seen.add(item["repository_id"])
        if not re.fullmatch(r"[0-9a-f]{40}", item["pinned_commit"]):
            raise SourceCollectionError("SOURCE_PIN_NOT_EXACT_COMMIT_SHA")
        if item["visibility"] not in {"public", "private"}:
            raise SourceCollectionError("SOURCE_VISIBILITY_INVALID")


def collect_one(api: GitHubAPI, entry: dict[str, Any], manifest: dict[str, Any],
                trusted_keys: dict[str, Any], now: datetime) -> dict[str, Any]:
    repo = entry["canonical_repository"]
    maximum_files = int(manifest["policy"].get("maximum_source_files", 20000))
    try:
        remote = api.get_json(f"/repos/{repo}")
        if remote.get("full_name", "").casefold() != repo.casefold():
            raise SourceCollectionError("REMOTE_CANONICAL_REPOSITORY_MISMATCH")
        if remote.get("node_id") != entry["repository_node_id"]:
            raise SourceCollectionError("REMOTE_REPOSITORY_NODE_ID_MISMATCH")
        if bool(remote.get("private")) != (entry["visibility"] == "private"):
            raise SourceCollectionError("REMOTE_REPOSITORY_VISIBILITY_MISMATCH")
        if remote.get("archived") or remote.get("disabled"):
            raise SourceCollectionError("REMOTE_REPOSITORY_NOT_ACTIVE")

        commit = api.get_json(f"/repos/{repo}/commits/{entry['pinned_commit']}")
        if commit.get("sha") != entry["pinned_commit"]:
            raise SourceCollectionError("REMOTE_EXACT_COMMIT_MISMATCH")
        commit_tree_sha = commit.get("commit", {}).get("tree", {}).get("sha")
        if not isinstance(commit_tree_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", commit_tree_sha):
            raise SourceCollectionError("REMOTE_COMMIT_TREE_SHA_MISSING")

        tree = api.get_json(f"/repos/{repo}/git/trees/{commit_tree_sha}?recursive=1")
        entries = git_tree_entries(tree, maximum_files)
        by_path = {item["path"]: item for item in entries}
        manifest_path = entry["package_manifest_path"]
        manifest_entry = by_path.get(manifest_path)
        if not manifest_entry or manifest_entry["type"] != "blob":
            raise SourceCollectionError("PACKAGE_MANIFEST_NOT_FOUND_AT_PIN")
        manifest_bytes, manifest_blob_sha = api.get_contents_file(repo, manifest_path, entry["pinned_commit"])
        if manifest_blob_sha != manifest_entry["sha"]:
            raise SourceCollectionError("PACKAGE_MANIFEST_BLOB_SHA_MISMATCH")
        package_json = json.loads(manifest_bytes.decode("utf-8"))
        actual_version = read_json_pointer(package_json, entry["package_version_key"])
        if str(actual_version) != str(entry["package_version"]):
            raise SourceCollectionError("PACKAGE_VERSION_MISMATCH")
        readme_entry = by_path.get(entry["readme_path"])
        if not readme_entry or readme_entry["type"] != "blob":
            raise SourceCollectionError("PACKAGE_README_NOT_FOUND_AT_PIN")
        for root in entry["skill_roots"]:
            if not isinstance(root, str) or root.startswith("/") or ".." in PurePosixPath(root).parts:
                raise SourceCollectionError("SKILL_ROOT_PATH_UNSAFE")
            if not any(x["path"].startswith(root.rstrip("/") + "/") and x["path"].endswith("/SKILL.md")
                       for x in entries):
                raise SourceCollectionError(f"NO_SKILL_ENTRYPOINT_UNDER:{root}")

        binding = {
            "canonical_repository": f"https://github.com/{remote['full_name']}",
            "repository_node_id": remote["node_id"],
            "package_version": str(actual_version),
            "commit_sha": commit["sha"],
            "commit_tree_sha": commit_tree_sha,
            "source_path": manifest_path,
            "package_manifest_path": manifest_path,
            "blob_sha": manifest_blob_sha,
            "package_digest": package_tree_digest(entries),
            "package_digest_algorithm": GIT_TREE_DIGEST_ALGORITHM,
            "package_file_count": sum(1 for x in entries if x["type"] == "blob"),
            "commit_signature_verified": commit.get("commit", {}).get("verification", {}).get("verified")
        }
        binding_digest = digest(binding)
        observed_at = utc_iso(now)
        expires_at = utc_iso(now + timedelta(days=int(manifest["policy"].get("source_evidence_ttl_days", 30))))
        evidence = {
            "evidence_id": f"HSAR-SOM-SOURCE-{entry['repository_id']}-{entry['pinned_commit'][:12]}",
            "component_id": entry["component_id"],
            "capability_id": manifest["source_capability_id"],
            "evidence_type": "source_snapshot",
            "outcome": "PASS",
            "observed_at": observed_at,
            "expires_at": expires_at,
            "source_binding": binding,
            "source_binding_digest": binding_digest
        }
        signed = sign_attestation(evidence, manifest["source_signing_key_id"], trusted_keys)
        return {
            "repository_id": entry["repository_id"],
            "component_id": entry["component_id"],
            "status": "SOURCE_ATTESTED",
            "remote_identity": {
                "full_name": remote["full_name"],
                "node_id": remote["node_id"],
                "visibility": "private" if remote.get("private") else "public",
                "default_branch": remote.get("default_branch")
            },
            "source_binding": binding,
            "source_binding_digest": binding_digest,
            "package_file_count": binding["package_file_count"],
            "evidence_record": signed
        }
    except (GitHubAPIError, SourceCollectionError, UnicodeDecodeError, json.JSONDecodeError, AssuranceError, KeyError, TypeError) as exc:
        return {
            "repository_id": entry.get("repository_id"),
            "component_id": entry.get("component_id"),
            "status": "UNVERIFIED",
            "failure_code": str(exc).split(":")[0][:120],
            "failure_detail": str(exc)[:400]
        }


def collect(manifest: dict[str, Any], api: GitHubAPI | None = None,
            trusted_keys: dict[str, Any] | None = None,
            now: datetime | None = None) -> dict[str, Any]:
    validate_source_manifest(manifest)
    api = api or GitHubAPI()
    trusted_keys = trusted_keys if trusted_keys is not None else load_trusted_keys()
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise SourceCollectionError("COLLECTION_TIME_MUST_BE_TIMEZONE_AWARE")
    results = [collect_one(api, item, manifest, trusted_keys, now) for item in manifest["sources"]]
    evidence = [item["evidence_record"] for item in results if item.get("evidence_record")]
    return {
        "schema_version": "1.0.0",
        "collector_id": COLLECTOR_ID,
        "collector_version": COLLECTOR_VERSION,
        "manifest_revision": manifest.get("manifest_revision"),
        "manifest_digest": digest(manifest),
        "collected_at": utc_iso(now),
        "repository_count": len(results),
        "source_attested_count": sum(1 for x in results if x["status"] == "SOURCE_ATTESTED"),
        "unverified_count": sum(1 for x in results if x["status"] == "UNVERIFIED"),
        "repositories": results,
        "evidence_records": evidence
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        result = collect(manifest)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, SourceCollectionError, AssuranceError) as exc:
        print(f"HSAR-SOM-SOURCE-COLLECTOR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "collector_id": result["collector_id"],
        "repository_count": result["repository_count"],
        "source_attested_count": result["source_attested_count"],
        "unverified_count": result["unverified_count"],
        "output": str(args.output)
    }, indent=2))
    return 0 if args.allow_partial or result["unverified_count"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
