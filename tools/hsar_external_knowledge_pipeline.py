#!/usr/bin/env python3
"""Read-only HSAR external technical knowledge pipeline. Never executes indexed tools."""
from __future__ import annotations

import argparse
import hashlib
import html
import ipaddress
import json
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.hsar_som_assurance import AssuranceError, digest as hso_digest, load_trusted_keys, sign_attestation
from tools.hsar_som_github_api import GitHubAPI, GitHubAPIError
from tools.hsar_som_source_attestation_collector import git_tree_entries, package_tree_digest

DEFAULT_MANIFEST = ROOT / "catalog" / "hsar-external-knowledge-source-manifest.json"
DEFAULT_MAPPING = ROOT / "catalog" / "hsar-external-knowledge-capability-mapping.json"
DEFAULT_EXECUTION = ROOT / "catalog" / "hsar-external-knowledge-execution-registry.json"
DEFAULT_PLUGINS = ROOT / "catalog" / "plugins.json"
CATEGORIES = [
    "CLI Tools", "GUI Tools", "Web Tools", "Systems/Services", "Networks",
    "Containers/Orchestration", "Manuals/Howtos/Tutorials", "Inspiring Lists",
    "Blogs/Podcasts/Videos", "Hacking/Penetration Testing",
    "Your daily knowledge and news", "Other Cheat Sheets",
    "Shell One-liners", "Shell Tricks", "Shell Functions",
]
PROCEDURES = {"shell_recipe", "shell_procedure", "shell_function"}
GENESIS = "0" * 64


class PipelineError(ValueError):
    """A source, contract, or evidence invariant failed."""


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def git_blob_sha(value: bytes) -> str:
    return hashlib.sha1(f"blob {len(value)}".encode("ascii") + bytes([0]) + value).hexdigest()


def parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def read_json(path: str | Path) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PipelineError(f"JSON_READ_FAILED:{path}:{exc}") from exc


def write_json(path: str | Path, value: Any) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clean(value: str) -> str:
    value = re.sub(r"<br\s*/?>", " ", value, flags=re.I)
    value = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def slug(value: str) -> str:
    return (re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-") or "item")[:42]


def normalize_url(value: str | None) -> str | None:
    if not value:
        return None
    try:
        parsed = urllib.parse.urlsplit(value.strip())
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            return None
        if parsed.username or parsed.password:
            return None
        host = parsed.hostname.encode("idna").decode("ascii").lower()
        port = parsed.port
        netloc = host if not port or (parsed.scheme.lower(), port) in {
            ("http", 80), ("https", 443)
        } else f"{host}:{port}"
        return urllib.parse.urlunsplit((
            parsed.scheme.lower(), netloc, parsed.path or "/", parsed.query, ""
        )).rstrip("/")
    except (ValueError, UnicodeError):
        return None


def validate_manifest(manifest: dict[str, Any]) -> None:
    required = {
        "schema_version", "source_id", "canonical_repository", "repository_node_id",
        "pinned_commit", "pinned_tree_sha", "readme_path", "readme_blob_sha",
        "license_path", "license_blob_sha", "license_spdx_id", "chapter_categories",
        "priority_resources", "freshness_policy", "evidence_signing_key_id",
    }
    if not isinstance(manifest, dict) or not required.issubset(manifest):
        raise PipelineError("SOURCE_MANIFEST_INCOMPLETE")
    if manifest["schema_version"] != "1.0.0":
        raise PipelineError("SOURCE_MANIFEST_VERSION_UNSUPPORTED")
    for field in ("pinned_commit", "pinned_tree_sha", "readme_blob_sha", "license_blob_sha"):
        if not re.fullmatch(r"[0-9a-f]{40}", str(manifest.get(field, ""))):
            raise PipelineError(f"SOURCE_PIN_INVALID:{field}")
    if manifest["license_spdx_id"] != "MIT":
        raise PipelineError("SOURCE_LICENSE_EXPECTED_MIT")
    categories = manifest["chapter_categories"]
    if not isinstance(categories, list) or len(categories) != 15 or set(categories) != set(CATEGORIES):
        raise PipelineError("SOURCE_CATEGORY_CONTRACT_MISMATCH")
    priority = manifest["priority_resources"]
    if not isinstance(priority, list) or not priority:
        raise PipelineError("PRIORITY_RESOURCE_LIST_INVALID")
    seen = set()
    for row in priority:
        if not isinstance(row, dict) or not {"title", "url", "github_repository"}.issubset(row):
            raise PipelineError("PRIORITY_RESOURCE_ENTRY_INVALID")
        if row["url"] in seen or not normalize_url(row["url"]):
            raise PipelineError("PRIORITY_RESOURCE_URL_DUPLICATE_OR_INVALID")
        seen.add(row["url"])


def fetch_pinned_source(
    manifest: dict[str, Any], api: GitHubAPI | None = None
) -> tuple[dict[str, Any], str]:
    api = api or GitHubAPI()
    repo = manifest["canonical_repository"]
    try:
        remote = api.get_json(f"/repos/{repo}")
        if remote.get("full_name", "").casefold() != repo.casefold():
            raise PipelineError("REMOTE_CANONICAL_REPOSITORY_MISMATCH")
        if remote.get("node_id") != manifest["repository_node_id"]:
            raise PipelineError("REMOTE_REPOSITORY_NODE_ID_MISMATCH")
        if remote.get("private") is not False or remote.get("archived") or remote.get("disabled"):
            raise PipelineError("REMOTE_SOURCE_NOT_PUBLIC_ACTIVE")
        license_spdx = (remote.get("license") or {}).get("spdx_id")
        if license_spdx != manifest["license_spdx_id"]:
            raise PipelineError("REMOTE_REPOSITORY_LICENSE_MISMATCH")

        commit = api.get_json(f"/repos/{repo}/commits/{manifest['pinned_commit']}")
        if commit.get("sha") != manifest["pinned_commit"]:
            raise PipelineError("REMOTE_EXACT_COMMIT_MISMATCH")
        commit_meta = commit.get("commit") or {}
        tree_sha = (commit_meta.get("tree") or {}).get("sha")
        if tree_sha != manifest["pinned_tree_sha"]:
            raise PipelineError("REMOTE_COMMIT_TREE_SHA_MISMATCH")

        tree = api.get_json(f"/repos/{repo}/git/trees/{tree_sha}?recursive=1")
        if tree.get("sha") != tree_sha or tree.get("truncated") is True:
            raise PipelineError("REMOTE_TREE_IDENTITY_OR_COMPLETENESS_FAILED")
        entries = git_tree_entries(tree, int(manifest.get("maximum_source_files", 5000)))
        by_path = {item["path"]: item for item in entries}
        for path_field, sha_field in (
            ("readme_path", "readme_blob_sha"),
            ("license_path", "license_blob_sha"),
        ):
            row = by_path.get(manifest[path_field])
            if not row or row.get("type") != "blob" or row.get("sha") != manifest[sha_field]:
                raise PipelineError(f"PINNED_BLOB_MISMATCH:{manifest[path_field]}")

        readme, readme_blob_sha = api.get_contents_file(
            repo, manifest["readme_path"], manifest["pinned_commit"]
        )
        license_bytes, license_blob_sha = api.get_contents_file(
            repo, manifest["license_path"], manifest["pinned_commit"]
        )
        if readme_blob_sha != manifest["readme_blob_sha"] or git_blob_sha(readme) != manifest["readme_blob_sha"]:
            raise PipelineError("README_GIT_BLOB_SHA_MISMATCH")
        if license_blob_sha != manifest["license_blob_sha"] or git_blob_sha(license_bytes) != manifest["license_blob_sha"]:
            raise PipelineError("LICENSE_GIT_BLOB_SHA_MISMATCH")
        if b"MIT License" not in license_bytes or b"Copyright (c) 2017 trimstray" not in license_bytes:
            raise PipelineError("MIT_LICENSE_NOTICE_MISMATCH")
    except GitHubAPIError as exc:
        raise PipelineError(f"GITHUB_API_FAILED:{exc.status}") from exc

    verification = commit_meta.get("verification") or {}
    tree_digest = package_tree_digest(entries)
    source = {
        "source_id": manifest["source_id"],
        "canonical_repository": repo,
        "repository_node_id": remote["node_id"],
        "visibility": "public",
        "pinned_commit": manifest["pinned_commit"],
        "pinned_tree_sha": tree_sha,
        "tree_entry_count": len(entries),
        "tree_digest_algorithm": "HSAR-GIT-TREE-SHA256-V1",
        "tree_digest_sha256": tree_digest,
        "readme_path": manifest["readme_path"],
        "readme_blob_sha": readme_blob_sha,
        "readme_sha256": sha256_bytes(readme),
        "readme_size_bytes": len(readme),
        "license_path": manifest["license_path"],
        "license_blob_sha": license_blob_sha,
        "license_spdx_id": license_spdx,
        "license_sha256": sha256_bytes(license_bytes),
        "commit_author_date": (commit_meta.get("author") or {}).get("date"),
        "commit_signature_verified": bool(verification.get("verified")),
        "commit_signature_reason": verification.get("reason"),
        "repository_pushed_at": remote.get("pushed_at"),
        "repository_archived": bool(remote.get("archived")),
        "source_digest_sha256": hso_digest({
            "repository": repo, "repository_node_id": remote["node_id"],
            "commit": manifest["pinned_commit"], "tree_sha": tree_sha,
            "tree_digest_sha256": tree_digest, "readme_blob_sha": readme_blob_sha,
            "license_blob_sha": license_blob_sha,
        }),
        "source_integrity_status": "PINNED_CONTENT_VERIFIED",
        "source_trust_status": (
            "EXTERNAL_SOURCE_SIGNATURE_NOT_VERIFIED"
            if not verification.get("verified") else "EXTERNAL_SOURCE_SIGNATURE_VERIFIED"
        ),
    }
    return source, readme.decode("utf-8")


def kind_for(category: str) -> str:
    return {
        "CLI Tools": "tool_reference", "GUI Tools": "tool_reference",
        "Web Tools": "web_reference", "Systems/Services": "system_service_reference",
        "Networks": "network_reference", "Containers/Orchestration": "container_orchestration_reference",
        "Manuals/Howtos/Tutorials": "tutorial_reference", "Inspiring Lists": "curated_list",
        "Blogs/Podcasts/Videos": "media_reference", "Hacking/Penetration Testing": "security_reference",
        "Your daily knowledge and news": "community_feed_reference",
        "Other Cheat Sheets": "cheatsheet_reference", "Shell One-liners": "shell_recipe",
        "Shell Tricks": "shell_procedure", "Shell Functions": "shell_function",
    }[category]


def parse_readme(text: str, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    resources: list[dict[str, Any]] = []
    category = subcategory = tool = None
    procedure = None
    in_fence = False
    fence_lang = ""
    fence_lines = 0
    trick_steps = 0
    trick_first = None

    def add(
        title: str, url: str | None, description: str, cat: str, sub: str | None,
        line: int, record_kind: str | None = None, extras: dict[str, Any] | None = None
    ) -> None:
        title = clean(title) or "Untitled resource"
        normalized = normalize_url(url)
        if url and not normalized:
            url = None
        resolved_kind = record_kind or kind_for(cat)
        risk = (
            "DUAL_USE_SECURITY_REVIEW_REQUIRED"
            if cat == "Hacking/Penetration Testing"
            else "COMMAND_EXECUTION_REVIEW_REQUIRED"
            if resolved_kind in PROCEDURES else "GENERAL_REVIEW_REQUIRED"
        )
        row = {
            "resource_id": f"tbsk-{slug(cat)}-{line:04d}-{slug(title)}",
            "source_id": manifest["source_id"], "record_type": resolved_kind,
            "title": title, "canonical_url": url, "normalized_url": normalized,
            "description": clean(description), "category": cat,
            "subcategory": clean(sub) if sub else None,
            "source_ref": {
                "repository": manifest["canonical_repository"],
                "commit": manifest["pinned_commit"],
                "path": manifest["readme_path"],
                "line_start": line, "line_end": line,
            },
            "trust_status": "UNVERIFIED_EXTERNAL_REFERENCE",
            "technical_validation_status": "NOT_RUN",
            "rights_status": "RESOURCE_LICENSE_UNKNOWN",
            "security_review_status": "NOT_RUN",
            "execution_eligibility": "DENIED",
            "execution_blockers": [
                "EXTERNAL_REFERENCE_ONLY", "TECHNICAL_VALIDATION_NOT_RUN",
                "RESOURCE_LICENSE_NOT_CLEARED", "SECURITY_REVIEW_NOT_RUN",
                "NO_RUNTIME_ATTESTATION", "NO_GOVERNANCE_APPROVAL",
            ],
            "risk_class": risk,
        }
        if extras:
            row.update(extras)
        resources.append(row)

    def flush() -> None:
        nonlocal procedure
        if procedure and category:
            proc_kind = "shell_function" if category == "Shell Functions" else "shell_recipe"
            add(
                procedure["title"], None, "", category,
                procedure.get("related_tool") or subcategory, procedure["line"], proc_kind,
                {
                    "related_tool": procedure.get("related_tool"),
                    "code_block_count": len(procedure["blocks"]),
                    "code_languages": sorted({
                        block["language"] for block in procedure["blocks"] if block["language"]
                    }),
                    "code_block_line_counts": [block["lines"] for block in procedure["blocks"]],
                    "code_text_embedded": False,
                },
            )
        procedure = None

    for number, raw in enumerate(text.splitlines(), start=1):
        h4 = re.match(r"^####\s+(.+)$", raw)
        if h4:
            flush()
            in_fence = False
            heading = re.sub(r"\s*\[TOC\].*$", "", clean(h4.group(1))).strip()
            category = next(
                (item for item in CATEGORIES if heading.casefold().startswith(item.casefold())),
                None,
            )
            subcategory = tool = None
            if category == "Shell Tricks":
                trick_steps, trick_first = 0, None
            continue
        if not category:
            continue
        shell_section = category in {"Shell One-liners", "Shell Functions"}
        if shell_section:
            if raw.strip().startswith((chr(96) * 3, "~~~")):
                if not in_fence:
                    in_fence = True
                    fence_lang = raw.strip()[3:].strip()
                    fence_lines = 0
                else:
                    in_fence = False
                    if procedure:
                        procedure["blocks"].append({"language": fence_lang, "lines": fence_lines})
                    fence_lines = 0
                continue
            if in_fence:
                fence_lines += 1
                continue
            h5 = re.match(r"^#####\s+(.+)$", raw)
            if h5:
                flush()
                match = re.search(r"Tool:\s*\[([^\]]+)\]\((https?://[^)]+)\)", h5.group(1), re.I)
                if category == "Shell One-liners" and match:
                    tool = clean(match.group(1))
                    subcategory = "Tool"
                    add(tool, match.group(2), "Tool referenced by shell one-liner recipes.",
                        category, "Tool", number, "tool_reference")
                else:
                    tool = None
                    sub = clean(h5.group(1))
                    subcategory = None if sub.casefold() == "table of contents" else sub
                continue
            h6 = re.match(r"^######\s+(.+)$", raw)
            if h6:
                flush()
                procedure = {
                    "title": clean(h6.group(1)), "line": number,
                    "related_tool": tool if category == "Shell One-liners" else None,
                    "blocks": [],
                }
                continue
        else:
            h5 = re.match(r"^#####\s+(.+)$", raw)
            if h5:
                subcategory = re.sub(
                    r"^:black_small_square:\s*", "", clean(h5.group(1))
                ).strip() or None
                continue
        if category == "Shell Tricks":
            if re.match(r"^\s*\d+\)", raw):
                trick_steps += 1
                if trick_first is None:
                    trick_first = number
            continue
        if "&nbsp;" not in raw:
            continue
        anchor = re.search(
            r"<a\s+[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", raw, re.I
        )
        if anchor:
            title = clean(anchor.group(2))
            url = html.unescape(anchor.group(1))
            description = re.sub(r"^[\s\-–—:]+", "", clean(raw[anchor.end():]))
        else:
            body = clean(raw)
            parts = re.split(r"\s+(?:-|–|—|:)\s+", body, maxsplit=1)
            title = parts[0] if parts else body
            description = parts[1] if len(parts) > 1 else ""
            url = None
        if title and len(title) <= 180 and title.casefold() != "table of contents":
            add(title, url, description, category, subcategory, number)

    flush()
    if trick_steps:
        add(
            "Interactive shell stabilization sequence", None,
            "A documented sequence to restore an interactive terminal shell.",
            "Shell Tricks", None, trick_first or 1, "shell_procedure",
            {"step_count": trick_steps, "steps_embedded": False},
        )
    if not resources:
        raise PipelineError("EXTRACTION_RETURNED_ZERO_RESOURCES")
    return resources


def quality_report(
    resources: list[dict[str, Any]], source: dict[str, Any],
    manifest: dict[str, Any], as_of: datetime,
    link_results: list[dict[str, Any]] | None = None,
    priority_results: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    counts = {category: 0 for category in CATEGORIES}
    urls: dict[str, list[str]] = {}
    for row in resources:
        if row["category"] in counts:
            counts[row["category"]] += 1
        if row.get("normalized_url"):
            urls.setdefault(row["normalized_url"], []).append(row["resource_id"])
    duplicates = [
        {"normalized_url": url, "resource_ids": ids}
        for url, ids in sorted(urls.items()) if len(ids) > 1
    ]
    for index, group in enumerate(duplicates, start=1):
        for resource_id in group["resource_ids"]:
            resource = next(item for item in resources if item["resource_id"] == resource_id)
            resource["duplicate_group_id"] = f"tbsk-duplicate-url-{index:04d}"
            resource["duplicate_of"] = (
                None if resource_id == group["resource_ids"][0] else group["resource_ids"][0]
            )
    missing_titles = [row["resource_id"] for row in resources if not row.get("title")]
    missing_descriptions = [
        row["resource_id"] for row in resources
        if row["record_type"] not in PROCEDURES and not row["description"]
    ]
    missing_urls = [
        row["resource_id"] for row in resources
        if row["record_type"] not in PROCEDURES and not row["canonical_url"]
    ]
    commit_date = parse_time(source.get("commit_author_date"))
    source_age = (as_of - commit_date).days if commit_date else None
    stale_after = int(manifest["freshness_policy"].get("source_snapshot_stale_after_days", 365))
    links, priorities = link_results or [], priority_results or []
    dead = [item for item in links if item["status"] == "DEAD"]
    stale = [item for item in priorities if item.get("freshness_status") == "STALE_UPSTREAM"]
    return {
        "status": "COMPLETE_WITH_LIMITATIONS" if links and priorities else "PARTIAL",
        "resource_count": len(resources),
        "category_count_expected": 15,
        "category_count_extracted": sum(1 for count in counts.values() if count),
        "category_counts": counts,
        "unique_url_count": len(urls),
        "duplicate_url_group_count": len(duplicates),
        "duplicate_resource_count": sum(len(group["resource_ids"]) - 1 for group in duplicates),
        "duplicate_url_groups": duplicates,
        "missing_title_count": len(missing_titles),
        "missing_title_resource_ids": missing_titles,
        "missing_description_count": len(missing_descriptions),
        "missing_description_resource_ids": missing_descriptions,
        "missing_url_count": len(missing_urls),
        "missing_url_resource_ids": missing_urls,
        "source_snapshot_age_days": source_age,
        "source_snapshot_stale_after_days": stale_after,
        "source_snapshot_freshness": (
            "STALE_SNAPSHOT" if source_age is not None and source_age > stale_after
            else "FRESH_OR_UNKNOWN"
        ),
        "link_validation_status": "NOT_RUN" if not links else "COMPLETED",
        "unique_links_checked": len(links),
        "dead_link_count": len(dead),
        "dead_link_resource_ids": sorted({
            resource_id for item in dead for resource_id in item["resource_ids"]
        }),
        "upstream_priority_validation_status": "NOT_RUN" if not priorities else "COMPLETED",
        "priority_resource_count": len(priorities),
        "stale_upstream_count": len(stale),
        "stale_upstream_resources": stale,
        "unassessed_resource_count": len(resources),
        "limitations": [
            "Parent repository MIT licensing does not establish the license of each linked third-party resource.",
            "GitHub metadata and link availability do not establish tool safety or functional correctness.",
            "No resource is execution-eligible from this pipeline.",
        ],
    }


def check_public_host(host: str, port: int) -> None:
    try:
        direct = ipaddress.ip_address(host)
        addresses = [direct]
    except ValueError:
        addresses = [
            ipaddress.ip_address(item[4][0])
            for item in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        ]
    if not addresses or any(not address.is_global for address in addresses):
        raise PipelineError("LINK_NON_PUBLIC_ADDRESS_DENIED")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> None:
        return None


def check_links(resources: list[dict[str, Any]], limit: int = 1200) -> list[dict[str, Any]]:
    groups: dict[str, list[str]] = {}
    for row in resources:
        if row.get("normalized_url"):
            groups.setdefault(row["normalized_url"], []).append(row["resource_id"])
    opener = urllib.request.build_opener(NoRedirect())
    results = []
    for url, ids in list(sorted(groups.items()))[:limit]:
        result = {"url": url, "resource_ids": ids, "status": "NOT_CHECKED", "http_status": None}
        try:
            parsed = urllib.parse.urlsplit(url)
            check_public_host(
                parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80)
            )
            request = urllib.request.Request(
                url, headers={"User-Agent": "HSAR-External-Knowledge-Link-Check/1.0"},
                method="HEAD",
            )
            try:
                with opener.open(request, timeout=8) as response:
                    status = response.getcode()
            except urllib.error.HTTPError as exc:
                status = exc.code
            result["http_status"] = status
            if 200 <= status < 300:
                result["status"] = "OK"
            elif 300 <= status < 400:
                result["status"] = "REDIRECT_REVIEW"
            elif status in {404, 410}:
                result["status"] = "DEAD"
            elif status in {401, 403}:
                result["status"] = "RESTRICTED"
            elif status == 429:
                result["status"] = "RATE_LIMITED"
            elif status >= 500:
                result["status"] = "TEMPORARY_FAILURE"
            else:
                result["status"] = "HTTP_ERROR"
        except PipelineError as exc:
            result["status"] = "SAFETY_BLOCKED"
            result["detail_code"] = str(exc).split(":")[0]
        except (OSError, urllib.error.URLError, TimeoutError) as exc:
            result["status"] = "NETWORK_ERROR"
            result["detail_code"] = type(exc).__name__
        results.append(result)
    return results


def verify_priority(
    manifest: dict[str, Any], as_of: datetime, api: GitHubAPI | None = None
) -> list[dict[str, Any]]:
    api = api or GitHubAPI()
    stale_after = int(manifest["freshness_policy"].get("upstream_stale_after_days", 365))
    results = []
    for item in manifest["priority_resources"]:
        row = {
            "title": item["title"], "source_url": item["url"],
            "requested_github_repository": item["github_repository"],
            "priority_reason": item.get("priority_reason"), "status": "NOT_VERIFIED",
        }
        try:
            remote = api.get_json(f"/repos/{item['github_repository']}")
            if not remote.get("full_name") or not remote.get("node_id"):
                raise PipelineError("UPSTREAM_REPOSITORY_IDENTITY_MISSING")
            pushed = parse_time(remote.get("pushed_at"))
            age = (as_of - pushed).days if pushed else None
            license_info = remote.get("license") or {}
            row.update({
                "canonical_github_repository": remote["full_name"],
                "repository_node_id": remote["node_id"],
                "default_branch": remote.get("default_branch"),
                "repository_archived": bool(remote.get("archived")),
                "pushed_at": remote.get("pushed_at"),
                "source_age_days": age,
                "stars_observed": remote.get("stargazers_count"),
                "license_spdx_id": license_info.get("spdx_id"),
                "rights_status": (
                    "LICENSE_IDENTIFIER_OBSERVED"
                    if license_info.get("spdx_id") not in {None, "NOASSERTION"}
                    else "RIGHTS_REVIEW_REQUIRED"
                ),
                "security_status": "NOT_ASSESSED",
                "functional_status": "NOT_TESTED",
            })
            stale = bool(remote.get("archived")) or (age is not None and age > stale_after)
            row["status"] = "UPSTREAM_STALE_OR_ARCHIVED" if stale else "UPSTREAM_METADATA_VERIFIED"
            row["freshness_status"] = "STALE_UPSTREAM" if stale else "RECENTLY_ACTIVE_OR_UNKNOWN"
        except GitHubAPIError as exc:
            row["status"] = "UNVERIFIED"
            row["failure_code"] = f"GITHUB_API_HTTP_{exc.status}"
        except PipelineError as exc:
            row["status"] = "UNVERIFIED"
            row["failure_code"] = str(exc).split(":")[0]
        results.append(row)
    return results


def build_mappings(
    mapping: dict[str, Any], resources: list[dict[str, Any]],
    plugin_catalog: dict[str, Any],
) -> list[dict[str, Any]]:
    plugin_keys = {
        item.get("plugin_key") for item in plugin_catalog.get("plugins", [])
        if isinstance(item, dict) and item.get("plugin_key")
    }
    output = []
    for item in mapping.get("mappings", []):
        targets = item.get("related_hso_plugin_keys", [])
        unknown = sorted(set(targets) - plugin_keys)
        if unknown:
            raise PipelineError("CAPABILITY_MAPPING_UNKNOWN_PLUGIN_KEYS:" + ",".join(unknown))
        categories = set(item.get("source_categories", []))
        keywords = [word.casefold() for word in item.get("title_keywords", [])]
        matched = [
            row for row in resources
            if row["category"] in categories
            or any(word in row["title"].casefold() for word in keywords)
        ]
        output.append({
            "mapping_id": item["mapping_id"],
            "capability_domain": item["capability_domain"],
            "related_hso_plugin_keys": targets,
            "mapping_relation": item.get("mapping_relation"),
            "mapping_status": "PROPOSED_CANDIDATE_MAPPING",
            "matched_resource_count": len(matched),
            "matched_resource_ids": [row["resource_id"] for row in matched],
            "invocation_state": "NOT_VERIFIED",
            "capability_evidence_state": "NOT_ESTABLISHED",
            "execution_authorized": False,
            "limitations": [
                "Taxonomy is not invocation proof.",
                "Catalog identity is not runtime readiness.",
            ],
        })
    if not output:
        raise PipelineError("CAPABILITY_MAPPING_EMPTY")
    return output


def check_execution_registry(
    registry: dict[str, Any], resource_ids: set[str]
) -> dict[str, Any]:
    if not isinstance(registry.get("entries"), list):
        raise PipelineError("EXECUTION_REGISTRY_ENTRIES_INVALID")
    if registry["entries"]:
        raise PipelineError("EXECUTION_REGISTRY_NON_EMPTY_PILOT_FAIL_CLOSED")
    policy = registry.get("admission_policy", {})
    if policy.get("default_decision") != "DENY" or policy.get("automatic_promotion") is not False:
        raise PipelineError("EXECUTION_REGISTRY_POLICY_INVALID")
    return {
        "status": "PASS", "default_decision": "DENY",
        "execution_registry_entry_count": 0, "execution_registry_empty": True,
        "resource_count": len(resource_ids), "execution_allowed_by_pipeline": False,
    }


def audit_chain(events: list[dict[str, Any]], when: datetime, run_id: str) -> list[dict[str, Any]]:
    output, previous = [], GENESIS
    for sequence, item in enumerate(events, 1):
        payload = {
            "sequence": sequence, "run_id": run_id, "occurred_at": iso(when),
            "event_type": item["event_type"], "stage": item["stage"],
            "payload": item.get("payload", {}), "previous_event_hash": previous,
        }
        current = sha256_text(canonical(payload))
        output.append({**payload, "event_hash": current})
        previous = current
    return output


def verify_audit(events: list[dict[str, Any]]) -> tuple[bool, str]:
    previous = GENESIS
    for sequence, event in enumerate(events, 1):
        if event.get("sequence") != sequence or event.get("previous_event_hash") != previous:
            return False, "AUDIT_SEQUENCE_OR_PREVIOUS_HASH_INVALID"
        payload = {key: value for key, value in event.items() if key != "event_hash"}
        current = sha256_text(canonical(payload))
        if event.get("event_hash") != current:
            return False, "AUDIT_EVENT_HASH_MISMATCH"
        previous = current
    return True, "VERIFIED"


def make_receipt(
    payload: dict[str, Any], manifest: dict[str, Any],
    trusted_keys: dict[str, Any], when: datetime, suffix: str,
) -> dict[str, Any]:
    receipt_digest = hso_digest(payload)
    key_id = manifest["evidence_signing_key_id"]
    evidence = {
        "evidence_id": f"HSAR-EXTKNOW-{suffix}-{manifest['pinned_commit'][:12]}",
        "component_id": "hsar-external-technical-knowledge-pipeline",
        "capability_id": "hsar-external-technical-knowledge",
        "evidence_type": "source_snapshot",
        "outcome": "PASS" if payload.get("evidence_outcome") == "PASS" else "PARTIAL",
        "observed_at": iso(when),
        "expires_at": iso(when + timedelta(days=int(
            manifest["freshness_policy"].get("evidence_ttl_days", 30)
        ))),
        "source_binding": {
            "source_id": manifest["source_id"],
            "pinned_commit": manifest["pinned_commit"],
            "source_digest_sha256": payload.get("source_digest_sha256"),
            "receipt_digest_sha256": receipt_digest,
            "receipt_type": payload.get("receipt_type"),
        },
    }
    try:
        signed = sign_attestation(evidence, key_id, trusted_keys)
        signature_status = "SIGNED_HMAC_SHA256"
        authenticity = "HSO_ROLE_SCOPED_ATTESTATION"
    except AssuranceError:
        signed = None
        signature_status = "NOT_SIGNED_TRUSTED_KEY_UNAVAILABLE"
        authenticity = "CONTENT_INTEGRITY_ONLY"
    return {
        **payload,
        "receipt_digest_sha256": receipt_digest,
        "signature_status": signature_status,
        "evidence_authenticity": authenticity,
        "evidence_record": signed,
    }


def append_hso_audit(path: str | Path, run_id: str, source_id: str, events: list[dict[str, Any]]) -> dict[str, Any]:
    """Append run gates to the same hash-chained ledger implementation used by HSO."""
    try:
        from tools.hso_super_orchestrator import AuditLog
    except ImportError as exc:
        raise PipelineError("HSO_AUDIT_LOG_DEPENDENCY_UNAVAILABLE") from exc
    from pathlib import Path as LocalPath
    ledger = AuditLog(LocalPath(path), run_id)
    last = None
    for event in events:
        last = ledger.emit(
            "HSAR_EXTERNAL_KNOWLEDGE_GATE",
            None,
            source_id=source_id,
            stage=event["stage"],
            event_type=event["event_type"],
            event_digest=sha256_text(canonical(event)),
        )
    if last is None:
        raise PipelineError("HSO_AUDIT_LOG_NO_EVENTS_APPENDED")
    return {
        "status": "APPENDED_TO_HSO_AUDIT_LOG",
        "ledger_path": str(LocalPath(path)),
        "last_event_id": last["event_id"],
        "last_event_hash": last["event_hash"],
        "last_sequence": last["sequence"],
    }


def run(args: argparse.Namespace) -> dict[str, Any]:
    manifest = read_json(args.manifest)
    validate_manifest(manifest)
    when = parse_time(args.as_of) if args.as_of else now_utc()
    if when is None:
        raise PipelineError("AS_OF_TIMESTAMP_INVALID")
    api = GitHubAPI()
    if args.live:
        source, readme = fetch_pinned_source(manifest, api)
    else:
        raw = Path(args.readme).read_bytes()
        readme = raw.decode("utf-8")
        source = {
            "source_id": manifest["source_id"],
            "canonical_repository": manifest["canonical_repository"],
            "pinned_commit": manifest["pinned_commit"],
            "readme_path": args.readme,
            "readme_blob_sha": git_blob_sha(raw),
            "readme_sha256": sha256_bytes(raw),
            "commit_author_date": None,
            "commit_signature_verified": False,
            "source_integrity_status": "FIXTURE_ONLY_NOT_SOURCE_ATTESTED",
            "source_trust_status": "TEST_FIXTURE",
        }

    resources = parse_readme(readme, manifest)
    links = check_links(resources, args.link_limit) if args.check_links else []
    priorities = verify_priority(manifest, when, api) if args.verify_priority else []
    mappings = build_mappings(
        read_json(args.mapping), resources, read_json(args.plugin_catalog)
    )
    governance = check_execution_registry(
        read_json(args.execution_registry), {row["resource_id"] for row in resources}
    )
    quality = quality_report(resources, source, manifest, when, links, priorities)
    run_id = f"{manifest['source_id']}:{manifest['pinned_commit']}:{iso(when)}"
    events = audit_chain([
        {"event_type": "INGESTION_SOURCE_BOUND", "stage": "G1",
         "payload": {"source_digest": source.get("source_digest_sha256")}},
        {"event_type": "RESOURCE_EXTRACTION_COMPLETED", "stage": "G2",
         "payload": {"resource_count": len(resources), "categories": quality["category_count_extracted"]}},
        {"event_type": "DATA_QUALITY_PROFILED", "stage": "G3",
         "payload": {"duplicate_groups": quality["duplicate_url_group_count"],
                     "link_status": quality["link_validation_status"]}},
        {"event_type": "UPSTREAM_METADATA_VALIDATION_COMPLETED", "stage": "G4",
         "payload": {"priority_count": len(priorities)}},
        {"event_type": "CAPABILITY_MAPPING_GENERATED", "stage": "G5",
         "payload": {"mapping_count": len(mappings)}},
        {"event_type": "EXECUTION_GOVERNANCE_CHECKED", "stage": "G6",
         "payload": governance},
        {"event_type": "EVIDENCE_RECEIPTS_PREPARED", "stage": "G7",
         "payload": {"receipt_count": 2}},
    ], when, run_id)
    chain_ok, chain_reason = verify_audit(events)
    if not chain_ok:
        raise PipelineError("AUDIT_CHAIN_INVALID:" + chain_reason)

    source_digest = source.get("source_digest_sha256") or hso_digest(source)
    evidence_outcome = (
        "PASS" if source.get("source_integrity_status") == "PINNED_CONTENT_VERIFIED"
        and quality["category_count_extracted"] == 15
        and governance["execution_registry_empty"]
        else "PARTIAL"
    )
    trusted_keys = load_trusted_keys()
    audit_anchor = (
        append_hso_audit(args.audit_log, run_id, manifest["source_id"], events)
        if args.audit_log else {
            "status": "NOT_APPENDED_TO_SHARED_HSO_LEDGER",
            "note": "Per-run audit-chain export is present; supply --audit-log from the HSO host to append to its shared AuditLog.",
        }
    )

    ingestion = make_receipt({
        "receipt_type": "HSAR_EXTERNAL_KNOWLEDGE_INGESTION",
        "schema_version": "1.0.0", "run_id": run_id, "created_at": iso(when),
        "source_binding": source,
        "extraction": {
            "resource_count": len(resources),
            "category_count": quality["category_count_extracted"],
            "category_counts": quality["category_counts"],
            "resource_snapshot_sha256": sha256_text(canonical(resources)),
        },
        "source_digest_sha256": source_digest,
        "audit_chain_status": "VERIFIED",
        "audit_anchor": audit_anchor,
        "evidence_outcome": evidence_outcome,
    }, manifest, trusted_keys, when, "INGESTION")
    validation = make_receipt({
        "receipt_type": "HSAR_EXTERNAL_KNOWLEDGE_VALIDATION",
        "schema_version": "1.0.0", "run_id": run_id, "created_at": iso(when),
        "quality_report": quality, "priority_upstream_validation": priorities,
        "capability_mappings": mappings, "governance": governance,
        "audit_chain_status": "VERIFIED", "audit_anchor": audit_anchor,
        "execution_registry_admission": "DENY_BY_DEFAULT",
        "execution_eligible_resource_count": 0,
        "evidence_outcome": "PARTIAL",
    }, manifest, trusted_keys, when, "VALIDATION")

    output = Path(args.out)
    write_json(output / "resource-snapshot.json", {
        "schema_version": "1.0.0", "source_id": manifest["source_id"],
        "source_binding": source, "resource_count": len(resources), "resources": resources,
    })
    write_json(output / "ingestion-receipt.json", ingestion)
    write_json(output / "validation-receipt.json", validation)
    write_json(output / "audit-chain.json", {
        "schema_version": "1.0.0", "run_id": run_id, "events": events,
        "verified": chain_ok, "verification_reason": chain_reason,
        "shared_hso_audit_log": audit_anchor,
    })
    if args.audit_log:
        write_json(output / "hso-audit-log-anchor.json", audit_anchor)
    return {
        "run_id": run_id,
        "source_integrity_status": source.get("source_integrity_status"),
        "resource_count": len(resources),
        "category_count": quality["category_count_extracted"],
        "category_counts": quality["category_counts"],
        "duplicate_url_group_count": quality["duplicate_url_group_count"],
        "missing_description_count": quality["missing_description_count"],
        "missing_url_count": quality["missing_url_count"],
        "source_snapshot_freshness": quality["source_snapshot_freshness"],
        "link_validation_status": quality["link_validation_status"],
        "priority_validation_count": len(priorities),
        "capability_mapping_count": len(mappings),
        "execution_registry_entry_count": 0,
        "audit_chain_status": "VERIFIED",
        "receipt_signature_status": ingestion["signature_status"],
        "shared_hso_audit_log": audit_anchor["status"],
        "output_directory": str(output),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    parser.add_argument("--mapping", default=str(DEFAULT_MAPPING))
    parser.add_argument("--plugin-catalog", default=str(DEFAULT_PLUGINS))
    parser.add_argument("--execution-registry", default=str(DEFAULT_EXECUTION))
    parser.add_argument("--readme", help="Local fixture input; not a source attestation.")
    parser.add_argument("--live", action="store_true", help="Fetch and verify exact pinned GitHub source.")
    parser.add_argument("--verify-priority", action="store_true")
    parser.add_argument("--check-links", action="store_true")
    parser.add_argument("--link-limit", type=int, default=1200)
    parser.add_argument("--as-of")
    parser.add_argument("--audit-log", help="Optional existing HSO AuditLog JSONL path; appends through HSO AuditLog.")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.live == bool(args.readme):
        parser.error("choose exactly one of --live or --readme")
    if args.link_limit < 1:
        parser.error("--link-limit must be positive")
    try:
        result = run(args)
    except (PipelineError, GitHubAPIError, AssuranceError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, indent=2))
        return 2
    status = "COMPLETED_WITH_LIMITATIONS" if result["receipt_signature_status"] != "SIGNED_HMAC_SHA256" else "COMPLETED_WITH_EVIDENCE"
    print(json.dumps({"status": status, **result}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
