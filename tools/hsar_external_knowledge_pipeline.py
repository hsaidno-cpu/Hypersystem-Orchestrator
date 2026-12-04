#!/usr/bin/env python3
"""Read-only HSAR external technical knowledge pipeline. Never executes indexed tools."""
from __future__ import annotations
import argparse, base64, hashlib, html, ipaddress, json, os, re, socket
import urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "catalog/hsar-external-knowledge-source-manifest.json"
MAPPING = ROOT / "catalog/hsar-external-knowledge-capability-mapping.json"
EXECUTION = ROOT / "catalog/hsar-external-knowledge-execution-registry.json"
PLUGINS = ROOT / "catalog/plugins.json"
CATEGORIES = [
    "CLI Tools", "GUI Tools", "Web Tools", "Systems/Services", "Networks",
    "Containers/Orchestration", "Manuals/Howtos/Tutorials", "Inspiring Lists",
    "Blogs/Podcasts/Videos", "Hacking/Penetration Testing",
    "Your daily knowledge and news", "Other Cheat Sheets", "Shell One-liners",
    "Shell Tricks", "Shell Functions",
]
PROCEDURES = {"shell_recipe", "shell_procedure", "shell_function"}
GENESIS = "0" * 64

class PipelineError(ValueError):
    pass

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def sha256_bytes(value):
    return hashlib.sha256(value).hexdigest()

def sha256_text(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def git_blob_sha(value):
    return hashlib.sha1(f"blob {len(value)}".encode("ascii") + bytes([0]) + value).hexdigest()

def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None

def now_utc():
    return datetime.now(timezone.utc)

def iso(value):
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PipelineError(f"JSON_READ_FAILED:{path}:{exc}") from exc

def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def clean(value):
    value = re.sub(r"<br\s*/?>", " ", value, flags=re.I)
    value = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()

def slug(value):
    return (re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-") or "item")[:42]

def normalize_url(value):
    if not value:
        return None
    try:
        p = urllib.parse.urlsplit(value.strip())
        if p.scheme.lower() not in {"http", "https"} or not p.hostname or p.username or p.password:
            return None
        host = p.hostname.encode("idna").decode("ascii").lower()
        port = p.port
        netloc = host if not port or (p.scheme.lower(), port) in {("http", 80), ("https", 443)} else f"{host}:{port}"
        return urllib.parse.urlunsplit((p.scheme.lower(), netloc, p.path or "/", p.query, "")).rstrip("/")
    except (ValueError, UnicodeError):
        return None

def validate_manifest(m):
    required = {
        "schema_version", "source_id", "canonical_repository", "repository_node_id",
        "pinned_commit", "pinned_tree_sha", "readme_path", "readme_blob_sha",
        "license_path", "license_blob_sha", "license_spdx_id", "chapter_categories",
        "priority_resources", "freshness_policy",
    }
    if not isinstance(m, dict) or not required.issubset(m):
        raise PipelineError("SOURCE_MANIFEST_INCOMPLETE")
    if m["schema_version"] != "1.0.0":
        raise PipelineError("SOURCE_MANIFEST_VERSION_UNSUPPORTED")
    for field in ("pinned_commit", "pinned_tree_sha", "readme_blob_sha", "license_blob_sha"):
        if not re.fullmatch(r"[0-9a-f]{40}", str(m.get(field, ""))):
            raise PipelineError(f"SOURCE_PIN_INVALID:{field}")
    if m["license_spdx_id"] != "MIT" or set(m["chapter_categories"]) != set(CATEGORIES) or len(m["chapter_categories"]) != 15:
        raise PipelineError("SOURCE_MANIFEST_LICENSE_OR_CATEGORY_MISMATCH")
    if not isinstance(m["priority_resources"], list) or not m["priority_resources"]:
        raise PipelineError("PRIORITY_RESOURCE_LIST_INVALID")
    for row in m["priority_resources"]:
        if not {"title", "url", "github_repository"}.issubset(row) or not normalize_url(row["url"]):
            raise PipelineError("PRIORITY_RESOURCE_ENTRY_INVALID")

def github_get(path):
    if not path.startswith("/") or path.startswith("//"):
        raise PipelineError("GITHUB_API_PATH_INVALID")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HSAR-External-Knowledge-Pipeline/1.0",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("HSAR_EXTERNAL_GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request("https://api.github.com" + path, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise PipelineError(f"GITHUB_API_HTTP_{exc.code}:{path}") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise PipelineError(f"GITHUB_API_FAILED:{path}:{exc}") from exc

def get_contents(repo, path, ref):
    query = urllib.parse.urlencode({"ref": ref})
    quoted = urllib.parse.quote(path, safe="/")
    value = github_get(f"/repos/{repo}/contents/{quoted}?{query}")
    if value.get("encoding") != "base64" or not isinstance(value.get("content"), str):
        raise PipelineError("SOURCE_CONTENT_ENCODING_UNSUPPORTED")
    try:
        return base64.b64decode(value["content"])
    except (ValueError, TypeError) as exc:
        raise PipelineError("SOURCE_CONTENT_BASE64_INVALID") from exc

def fetch_source(m):
    repo = m["canonical_repository"]
    remote = github_get(f"/repos/{repo}")
    if remote.get("full_name", "").casefold() != repo.casefold():
        raise PipelineError("REMOTE_REPOSITORY_IDENTITY_MISMATCH")
    if remote.get("node_id") != m["repository_node_id"]:
        raise PipelineError("REMOTE_NODE_ID_MISMATCH")
    if remote.get("private") is not False or remote.get("archived") or remote.get("disabled"):
        raise PipelineError("REMOTE_SOURCE_NOT_PUBLIC_ACTIVE")
    license_spdx = (remote.get("license") or {}).get("spdx_id")
    if license_spdx != m["license_spdx_id"]:
        raise PipelineError("REMOTE_LICENSE_MISMATCH")
    commit = github_get(f"/repos/{repo}/commits/{m['pinned_commit']}")
    if commit.get("sha") != m["pinned_commit"]:
        raise PipelineError("REMOTE_COMMIT_MISMATCH")
    meta = commit.get("commit") or {}
    tree_sha = (meta.get("tree") or {}).get("sha")
    if tree_sha != m["pinned_tree_sha"]:
        raise PipelineError("REMOTE_TREE_SHA_MISMATCH")
    tree = github_get(f"/repos/{repo}/git/trees/{tree_sha}?recursive=1")
    if tree.get("sha") != tree_sha or tree.get("truncated") is True or not isinstance(tree.get("tree"), list):
        raise PipelineError("REMOTE_TREE_INCOMPLETE_OR_MISMATCH")
    entries = sorted([{
        "path": x.get("path"), "mode": x.get("mode"), "type": x.get("type"),
        "sha": x.get("sha"), "size": x.get("size"),
    } for x in tree["tree"]], key=lambda x: str(x["path"]))
    by_path = {x["path"]: x for x in entries}
    for path_field, sha_field in (("readme_path", "readme_blob_sha"), ("license_path", "license_blob_sha")):
        row = by_path.get(m[path_field])
        if not row or row["type"] != "blob" or row["sha"] != m[sha_field]:
            raise PipelineError(f"PINNED_BLOB_MISMATCH:{m[path_field]}")
    readme = get_contents(repo, m["readme_path"], m["pinned_commit"])
    lic = get_contents(repo, m["license_path"], m["pinned_commit"])
    if git_blob_sha(readme) != m["readme_blob_sha"] or git_blob_sha(lic) != m["license_blob_sha"]:
        raise PipelineError("GIT_BLOB_SHA_MISMATCH")
    if b"MIT License" not in lic or b"Copyright (c) 2017 trimstray" not in lic:
        raise PipelineError("LICENSE_NOTICE_MISMATCH")
    tree_digest = sha256_text(canonical(entries))
    source = {
        "source_id": m["source_id"], "canonical_repository": repo,
        "repository_node_id": remote["node_id"], "visibility": "public",
        "pinned_commit": m["pinned_commit"], "pinned_tree_sha": tree_sha,
        "tree_entry_count": len(entries), "tree_digest_algorithm": "HSAR-EXTERNAL-GIT-TREE-SHA256-V1",
        "tree_digest_sha256": tree_digest, "readme_path": m["readme_path"],
        "readme_blob_sha": m["readme_blob_sha"], "readme_sha256": sha256_bytes(readme),
        "readme_size_bytes": len(readme), "license_path": m["license_path"],
        "license_blob_sha": m["license_blob_sha"], "license_spdx_id": license_spdx,
        "license_sha256": sha256_bytes(lic), "commit_author_date": (meta.get("author") or {}).get("date"),
        "commit_signature_verified": bool((meta.get("verification") or {}).get("verified")),
        "commit_signature_reason": (meta.get("verification") or {}).get("reason"),
        "repository_pushed_at": remote.get("pushed_at"),
        "repository_archived": bool(remote.get("archived")),
        "source_digest_sha256": sha256_text(canonical({
            "repository": repo, "node_id": remote["node_id"], "commit": m["pinned_commit"],
            "tree_sha": tree_sha, "tree_digest": tree_digest,
            "readme_blob_sha": m["readme_blob_sha"], "license_blob_sha": m["license_blob_sha"],
        })),
        "source_integrity_status": "PINNED_CONTENT_VERIFIED",
        "source_trust_status": "EXTERNAL_SOURCE_SIGNATURE_NOT_VERIFIED" if not (meta.get("verification") or {}).get("verified") else "EXTERNAL_SOURCE_SIGNATURE_VERIFIED",
    }
    return source, readme.decode("utf-8")

def kind_for(category):
    return {
        "CLI Tools": "tool_reference", "GUI Tools": "tool_reference", "Web Tools": "web_reference",
        "Systems/Services": "system_service_reference", "Networks": "network_reference",
        "Containers/Orchestration": "container_orchestration_reference",
        "Manuals/Howtos/Tutorials": "tutorial_reference", "Inspiring Lists": "curated_list",
        "Blogs/Podcasts/Videos": "media_reference", "Hacking/Penetration Testing": "security_reference",
        "Your daily knowledge and news": "community_feed_reference", "Other Cheat Sheets": "cheatsheet_reference",
        "Shell One-liners": "shell_recipe", "Shell Tricks": "shell_procedure", "Shell Functions": "shell_function",
    }[category]

def parse_readme(text, m):
    resources = []
    category = subcategory = tool = None
    procedure = None
    in_fence = False
    fence_lang = ""
    fence_lines = 0
    trick_steps = 0
    trick_first = None

    def add(title, url, description, cat, sub, line, record_kind=None, extras=None):
        title = clean(title) or "Untitled resource"
        normalized = normalize_url(url)
        if url and not normalized:
            url = None
        record_kind = record_kind or kind_for(cat)
        risk = "DUAL_USE_SECURITY_REVIEW_REQUIRED" if cat == "Hacking/Penetration Testing" else (
            "COMMAND_EXECUTION_REVIEW_REQUIRED" if record_kind in PROCEDURES else "GENERAL_REVIEW_REQUIRED"
        )
        row = {
            "resource_id": f"tbsk-{slug(cat)}-{line:04d}-{slug(title)}",
            "source_id": m["source_id"], "record_type": record_kind, "title": title,
            "canonical_url": url, "normalized_url": normalized, "description": clean(description),
            "category": cat, "subcategory": clean(sub) if sub else None,
            "source_ref": {"repository": m["canonical_repository"], "commit": m["pinned_commit"],
                           "path": m["readme_path"], "line_start": line, "line_end": line},
            "trust_status": "UNVERIFIED_EXTERNAL_REFERENCE", "technical_validation_status": "NOT_RUN",
            "rights_status": "RESOURCE_LICENSE_UNKNOWN", "security_review_status": "NOT_RUN",
            "execution_eligibility": "DENIED",
            "execution_blockers": ["EXTERNAL_REFERENCE_ONLY", "TECHNICAL_VALIDATION_NOT_RUN",
                                   "RESOURCE_LICENSE_NOT_CLEARED", "SECURITY_REVIEW_NOT_RUN",
                                   "NO_RUNTIME_ATTESTATION", "NO_GOVERNANCE_APPROVAL"],
            "risk_class": risk,
        }
        if extras:
            row.update(extras)
        resources.append(row)

    def flush():
        nonlocal procedure
        if procedure and category:
            proc_kind = "shell_function" if category == "Shell Functions" else "shell_recipe"
            add(procedure["title"], None, "", category, procedure.get("related_tool") or subcategory,
                procedure["line"], proc_kind, {
                    "related_tool": procedure.get("related_tool"),
                    "code_block_count": len(procedure["blocks"]),
                    "code_languages": sorted({x["language"] for x in procedure["blocks"] if x["language"]}),
                    "code_block_line_counts": [x["lines"] for x in procedure["blocks"]],
                    "code_text_embedded": False,
                })
        procedure = None

    for number, raw in enumerate(text.splitlines(), 1):
        h4 = re.match(r"^####\s+(.+)$", raw)
        if h4:
            flush()
            in_fence = False
            heading = re.sub(r"\s*\[TOC\].*$", "", clean(h4.group(1))).strip()
            category = next((x for x in CATEGORIES if heading.casefold().startswith(x.casefold())), None)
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
                    add(tool, match.group(2), "Tool referenced by shell one-liner recipes.", category, "Tool", number, "tool_reference")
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
                subcategory = re.sub(r"^:black_small_square:\s*", "", clean(h5.group(1))).strip() or None
                continue
        if category == "Shell Tricks":
            if re.match(r"^\s*\d+\)", raw):
                trick_steps += 1
                if trick_first is None:
                    trick_first = number
            continue
        if "&nbsp;" not in raw:
            continue
        anchor = re.search(r"<a\s+[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", raw, re.I)
        if anchor:
            title, url = clean(anchor.group(2)), html.unescape(anchor.group(1))
            desc = re.sub(r"^[\s\-–—:]+", "", clean(raw[anchor.end():]))
        else:
            body = clean(raw)
            parts = re.split(r"\s+(?:-|–|—|:)\s+", body, maxsplit=1)
            title = parts[0] if parts else body
            desc = parts[1] if len(parts) > 1 else ""
            url = None
        if title and len(title) <= 180 and title.casefold() != "table of contents":
            add(title, url, desc, category, subcategory, number)
    flush()
    if trick_steps:
        add("Interactive shell stabilization sequence", None,
            "A documented sequence to restore an interactive terminal shell.",
            "Shell Tricks", None, trick_first or 1, "shell_procedure",
            {"step_count": trick_steps, "steps_embedded": False})
    if not resources:
        raise PipelineError("EXTRACTION_RETURNED_ZERO_RESOURCES")
    return resources

def quality_report(resources, source, manifest, as_of, link_results=None, priority_results=None):
    counts = {x: 0 for x in CATEGORIES}
    urls = {}
    for row in resources:
        if row["category"] in counts:
            counts[row["category"]] += 1
        key = row.get("normalized_url")
        if key:
            urls.setdefault(key, []).append(row["resource_id"])
    duplicates = [{"normalized_url": key, "resource_ids": ids}
                  for key, ids in sorted(urls.items()) if len(ids) > 1]
    for ix, group in enumerate(duplicates, 1):
        for rid in group["resource_ids"]:
            row = next(x for x in resources if x["resource_id"] == rid)
            row["duplicate_group_id"] = f"tbsk-duplicate-url-{ix:04d}"
            row["duplicate_of"] = None if rid == group["resource_ids"][0] else group["resource_ids"][0]
    missing_desc = [x["resource_id"] for x in resources if x["record_type"] not in PROCEDURES and not x["description"]]
    missing_url = [x["resource_id"] for x in resources if x["record_type"] not in PROCEDURES and not x["canonical_url"]]
    missing_title = [x["resource_id"] for x in resources if not x["title"]]
    commit_date = parse_time(source.get("commit_author_date"))
    age = (as_of - commit_date).days if commit_date else None
    stale_days = int(manifest["freshness_policy"].get("source_snapshot_stale_after_days", 365))
    links, priorities = link_results or [], priority_results or []
    dead = [x for x in links if x["status"] == "DEAD"]
    stale = [x for x in priorities if x.get("freshness_status") == "STALE_UPSTREAM"]
    return {
        "status": "COMPLETE_WITH_LIMITATIONS" if links and priorities else "PARTIAL",
        "resource_count": len(resources), "category_count_expected": 15,
        "category_count_extracted": sum(1 for v in counts.values() if v),
        "category_counts": counts, "unique_url_count": len(urls),
        "duplicate_url_group_count": len(duplicates),
        "duplicate_resource_count": sum(len(x["resource_ids"]) - 1 for x in duplicates),
        "duplicate_url_groups": duplicates,
        "missing_title_count": len(missing_title), "missing_title_resource_ids": missing_title,
        "missing_description_count": len(missing_desc), "missing_description_resource_ids": missing_desc,
        "missing_url_count": len(missing_url), "missing_url_resource_ids": missing_url,
        "source_snapshot_age_days": age, "source_snapshot_stale_after_days": stale_days,
        "source_snapshot_freshness": "STALE_SNAPSHOT" if age is not None and age > stale_days else "FRESH_OR_UNKNOWN",
        "link_validation_status": "NOT_RUN" if not links else "COMPLETED",
        "unique_links_checked": len(links), "dead_link_count": len(dead),
        "dead_link_resource_ids": sorted({rid for x in dead for rid in x["resource_ids"]}),
        "upstream_priority_validation_status": "NOT_RUN" if not priorities else "COMPLETED",
        "priority_resource_count": len(priorities), "stale_upstream_count": len(stale),
        "stale_upstream_resources": stale,
        "unassessed_resource_count": len(resources),
        "limitations": [
            "Parent repository MIT license does not establish license of each linked third-party resource.",
            "GitHub metadata and URL availability do not establish safety or functional correctness.",
            "No resource is execution-eligible from this pipeline.",
        ],
    }

def check_public_host(host, port):
    try:
        ip = ipaddress.ip_address(host)
        addresses = [ip]
    except ValueError:
        addresses = [ipaddress.ip_address(x[4][0]) for x in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    if not addresses or any(not x.is_global for x in addresses):
        raise PipelineError("LINK_NON_PUBLIC_ADDRESS_DENIED")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def check_links(resources, limit=1200):
    groups = {}
    for row in resources:
        if row.get("normalized_url"):
            groups.setdefault(row["normalized_url"], []).append(row["resource_id"])
    opener = urllib.request.build_opener(NoRedirect())
    results = []
    for url, ids in list(sorted(groups.items()))[:limit]:
        row = {"url": url, "resource_ids": ids, "status": "NOT_CHECKED", "http_status": None}
        try:
            p = urllib.parse.urlsplit(url)
            check_public_host(p.hostname, p.port or (443 if p.scheme == "https" else 80))
            req = urllib.request.Request(url, headers={"User-Agent": "HSAR-External-Knowledge-Link-Check/1.0"}, method="HEAD")
            try:
                with opener.open(req, timeout=8) as response:
                    code = response.getcode()
            except urllib.error.HTTPError as exc:
                code = exc.code
            row["http_status"] = code
            if 200 <= code < 300: row["status"] = "OK"
            elif 300 <= code < 400: row["status"] = "REDIRECT_REVIEW"
            elif code in {404, 410}: row["status"] = "DEAD"
            elif code in {401, 403}: row["status"] = "RESTRICTED"
            elif code == 429: row["status"] = "RATE_LIMITED"
            elif code >= 500: row["status"] = "TEMPORARY_FAILURE"
            else: row["status"] = "HTTP_ERROR"
        except PipelineError as exc:
            row["status"] = "SAFETY_BLOCKED"
            row["detail_code"] = str(exc).split(":")[0]
        except (OSError, urllib.error.URLError, TimeoutError) as exc:
            row["status"] = "NETWORK_ERROR"
            row["detail_code"] = type(exc).__name__
        results.append(row)
    return results

def verify_priority(manifest, as_of):
    result = []
    stale_days = int(manifest["freshness_policy"].get("upstream_stale_after_days", 365))
    for item in manifest["priority_resources"]:
        row = {"title": item["title"], "source_url": item["url"],
               "requested_github_repository": item["github_repository"],
               "priority_reason": item.get("priority_reason"), "status": "NOT_VERIFIED"}
        try:
            repo = github_get(f"/repos/{item['github_repository']}")
            if not repo.get("full_name") or not repo.get("node_id"):
                raise PipelineError("UPSTREAM_IDENTITY_MISSING")
            pushed = parse_time(repo.get("pushed_at"))
            age = (as_of - pushed).days if pushed else None
            license_info = repo.get("license") or {}
            row.update({
                "canonical_github_repository": repo["full_name"], "repository_node_id": repo["node_id"],
                "default_branch": repo.get("default_branch"), "repository_archived": bool(repo.get("archived")),
                "pushed_at": repo.get("pushed_at"), "source_age_days": age,
                "stars_observed": repo.get("stargazers_count"), "license_spdx_id": license_info.get("spdx_id"),
                "rights_status": "LICENSE_IDENTIFIER_OBSERVED" if license_info.get("spdx_id") not in {None, "NOASSERTION"} else "RIGHTS_REVIEW_REQUIRED",
                "security_status": "NOT_ASSESSED", "functional_status": "NOT_TESTED",
            })
            stale = bool(repo.get("archived")) or (age is not None and age > stale_days)
            row["status"] = "UPSTREAM_STALE_OR_ARCHIVED" if stale else "UPSTREAM_METADATA_VERIFIED"
            row["freshness_status"] = "STALE_UPSTREAM" if stale else "RECENTLY_ACTIVE_OR_UNKNOWN"
        except PipelineError as exc:
            row["status"] = "UNVERIFIED"
            row["failure_code"] = str(exc).split(":")[0]
        result.append(row)
    return result

def build_mappings(mapping, resources, plugin_catalog):
    keys = {x.get("plugin_key") for x in plugin_catalog.get("plugins", []) if isinstance(x, dict)}
    out = []
    for item in mapping.get("mappings", []):
        targets = item.get("related_hso_plugin_keys", [])
        unknown = sorted(set(targets) - keys)
        if unknown:
            raise PipelineError("CAPABILITY_MAPPING_UNKNOWN_PLUGIN_KEYS:" + ",".join(unknown))
        cats, words = set(item.get("source_categories", [])), [x.casefold() for x in item.get("title_keywords", [])]
        found = [x for x in resources if x["category"] in cats or any(w in x["title"].casefold() for w in words)]
        out.append({
            "mapping_id": item["mapping_id"], "capability_domain": item["capability_domain"],
            "related_hso_plugin_keys": targets, "mapping_relation": item.get("mapping_relation"),
            "mapping_status": "PROPOSED_CANDIDATE_MAPPING", "matched_resource_count": len(found),
            "matched_resource_ids": [x["resource_id"] for x in found],
            "invocation_state": "NOT_VERIFIED", "capability_evidence_state": "NOT_ESTABLISHED",
            "execution_authorized": False,
            "limitations": ["Taxonomy is not invocation proof.", "Catalog identity is not runtime readiness."],
        })
    if not out:
        raise PipelineError("CAPABILITY_MAPPING_EMPTY")
    return out

def check_execution_registry(registry, resource_ids):
    if not isinstance(registry.get("entries"), list):
        raise PipelineError("EXECUTION_REGISTRY_ENTRIES_INVALID")
    if registry["entries"]:
        raise PipelineError("EXECUTION_REGISTRY_NON_EMPTY_PILOT_FAIL_CLOSED")
    policy = registry.get("admission_policy", {})
    if policy.get("default_decision") != "DENY" or policy.get("automatic_promotion") is not False:
        raise PipelineError("EXECUTION_REGISTRY_POLICY_INVALID")
    return {"status": "PASS", "default_decision": "DENY", "execution_registry_entry_count": 0,
            "execution_registry_empty": True, "resource_count": len(resource_ids),
            "execution_allowed_by_pipeline": False}

def audit_chain(events, when, run_id):
    out, previous = [], GENESIS
    for seq, item in enumerate(events, 1):
        payload = {"sequence": seq, "run_id": run_id, "occurred_at": iso(when),
                   "event_type": item["event_type"], "stage": item["stage"],
                   "payload": item.get("payload", {}), "previous_event_hash": previous}
        current = sha256_text(canonical(payload))
        out.append({**payload, "event_hash": current})
        previous = current
    return out

def verify_audit(events):
    previous = GENESIS
    for seq, event in enumerate(events, 1):
        if event.get("sequence") != seq or event.get("previous_event_hash") != previous:
            return False, "AUDIT_SEQUENCE_OR_PREVIOUS_HASH_INVALID"
        payload = {k: v for k, v in event.items() if k != "event_hash"}
        current = sha256_text(canonical(payload))
        if event.get("event_hash") != current:
            return False, "AUDIT_EVENT_HASH_MISMATCH"
        previous = current
    return True, "VERIFIED"

def make_receipt(payload):
    return {**payload, "receipt_digest_sha256": sha256_text(canonical(payload)),
            "signature_status": "NOT_SIGNED_BY_TRUSTED_ATTESTATION_KEY",
            "evidence_authenticity": "CONTENT_INTEGRITY_ONLY"}

def run(args):
    manifest = read_json(args.manifest)
    validate_manifest(manifest)
    when = parse_time(args.as_of) if args.as_of else now_utc()
    if when is None:
        raise PipelineError("AS_OF_TIMESTAMP_INVALID")
    if args.live:
        source, readme = fetch_source(manifest)
    else:
        raw = Path(args.readme).read_bytes()
        readme = raw.decode("utf-8")
        source = {
            "source_id": manifest["source_id"], "canonical_repository": manifest["canonical_repository"],
            "pinned_commit": manifest["pinned_commit"], "readme_path": args.readme,
            "readme_blob_sha": git_blob_sha(raw), "readme_sha256": sha256_bytes(raw),
            "commit_author_date": None, "commit_signature_verified": False,
            "source_integrity_status": "FIXTURE_ONLY_NOT_SOURCE_ATTESTED",
            "source_trust_status": "TEST_FIXTURE",
        }
    resources = parse_readme(readme, manifest)
    links = check_links(resources, args.link_limit) if args.check_links else []
    priorities = verify_priority(manifest, when) if args.verify_priority else []
    mapping = build_mappings(read_json(args.mapping), resources, read_json(args.plugin_catalog))
    governance = check_execution_registry(read_json(args.execution_registry), {x["resource_id"] for x in resources})
    quality = quality_report(resources, source, manifest, when, links, priorities)
    run_id = f"{manifest['source_id']}:{manifest['pinned_commit']}:{iso(when)}"
    events = audit_chain([
        {"event_type": "INGESTION_SOURCE_BOUND", "stage": "G1", "payload": {"source_digest": source.get("source_digest_sha256")}},
        {"event_type": "RESOURCE_EXTRACTION_COMPLETED", "stage": "G2", "payload": {"resource_count": len(resources), "categories": quality["category_count_extracted"]}},
        {"event_type": "DATA_QUALITY_PROFILED", "stage": "G3", "payload": {"duplicate_groups": quality["duplicate_url_group_count"], "link_status": quality["link_validation_status"]}},
        {"event_type": "UPSTREAM_METADATA_VALIDATION_COMPLETED", "stage": "G4", "payload": {"priority_count": len(priorities)}},
        {"event_type": "CAPABILITY_MAPPING_GENERATED", "stage": "G5", "payload": {"mapping_count": len(mapping)}},
        {"event_type": "EXECUTION_GOVERNANCE_CHECKED", "stage": "G6", "payload": governance},
        {"event_type": "EVIDENCE_RECEIPTS_PREPARED", "stage": "G7", "payload": {"receipt_count": 2}},
    ], when, run_id)
    audit_ok, audit_reason = verify_audit(events)
    if not audit_ok:
        raise PipelineError("AUDIT_CHAIN_INVALID:" + audit_reason)
    source_digest = source.get("source_digest_sha256") or sha256_text(canonical(source))
    ingest = make_receipt({
        "receipt_type": "HSAR_EXTERNAL_KNOWLEDGE_INGESTION", "schema_version": "1.0.0",
        "run_id": run_id, "created_at": iso(when), "source_binding": source,
        "extraction": {"resource_count": len(resources), "category_count": quality["category_count_extracted"],
                       "category_counts": quality["category_counts"],
                       "resource_snapshot_sha256": sha256_text(canonical(resources))},
        "source_digest_sha256": source_digest, "audit_chain_status": "VERIFIED",
    })
    validation = make_receipt({
        "receipt_type": "HSAR_EXTERNAL_KNOWLEDGE_VALIDATION", "schema_version": "1.0.0",
        "run_id": run_id, "created_at": iso(when), "quality_report": quality,
        "priority_upstream_validation": priorities, "capability_mappings": mapping,
        "governance": governance, "audit_chain_status": "VERIFIED",
        "execution_registry_admission": "DENY_BY_DEFAULT", "execution_eligible_resource_count": 0,
    })
    output = Path(args.out)
    write_json(output / "resource-snapshot.json", {
        "schema_version": "1.0.0", "source_id": manifest["source_id"],
        "source_binding": source, "resource_count": len(resources), "resources": resources,
    })
    write_json(output / "ingestion-receipt.json", ingest)
    write_json(output / "validation-receipt.json", validation)
    write_json(output / "audit-chain.json", {
        "schema_version": "1.0.0", "run_id": run_id, "events": events,
        "verified": audit_ok, "verification_reason": audit_reason,
    })
    return {"run_id": run_id, "source_integrity_status": source.get("source_integrity_status"),
            "resource_count": len(resources), "category_count": quality["category_count_extracted"],
            "category_counts": quality["category_counts"], "duplicate_url_group_count": quality["duplicate_url_group_count"],
            "missing_description_count": quality["missing_description_count"], "missing_url_count": quality["missing_url_count"],
            "source_snapshot_freshness": quality["source_snapshot_freshness"],
            "link_validation_status": quality["link_validation_status"],
            "priority_validation_count": len(priorities), "capability_mapping_count": len(mapping),
            "execution_registry_entry_count": 0, "audit_chain_status": "VERIFIED",
            "output_directory": str(output)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=str(MANIFEST))
    parser.add_argument("--mapping", default=str(MAPPING))
    parser.add_argument("--plugin-catalog", default=str(PLUGINS))
    parser.add_argument("--execution-registry", default=str(EXECUTION))
    parser.add_argument("--readme", help="Local fixture input; not a source attestation.")
    parser.add_argument("--live", action="store_true", help="Fetch and verify exact pinned GitHub source.")
    parser.add_argument("--verify-priority", action="store_true")
    parser.add_argument("--check-links", action="store_true")
    parser.add_argument("--link-limit", type=int, default=1200)
    parser.add_argument("--as-of")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.live == bool(args.readme):
        parser.error("choose exactly one of --live or --readme")
    if args.link_limit < 1:
        parser.error("--link-limit must be positive")
    try:
        result = run(args)
    except PipelineError as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps({"status": "COMPLETED_WITH_EVIDENCE", **result}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
