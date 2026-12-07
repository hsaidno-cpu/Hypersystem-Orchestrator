#!/usr/bin/env python3
"""ASC-G1 read-only reconciliation of plugin, HSAR, source and runtime identities."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
INPUTS = {
    "plugin_catalog": "catalog/plugins.json",
    "repository_registry": "catalog/repositories.json",
    "descriptor_registry": "catalog/plugin-descriptor-registry.json",
    "runtime_capabilities": "catalog/hso-runtime-capabilities.json",
    "routing_policy": "catalog/hso-routing-policy.json",
    "execution_policy": "governance/hso-execution-policy.json",
    "identity_crosswalk": "catalog/asc-hsar-identity-crosswalk.json",
    "hsar_component_snapshot": "evidence/asc-g1/hsar-component-registry-snapshot-2026-12-07.json",
    "hsar_release_directive": "evidence/asc-g1/hsar-0.6.8-reconciliation-directive-2026-12-03.json",
    "private_repository_readback": "evidence/asc-g1/private-repository-readback-2026-12-07.json",
    "source_baseline_manifest": "evidence/asc-g1/source-baseline-manifest-2026-12-07.json",
}
REPORT_SCHEMA_PATH = ROOT / "contracts" / "hso-asc-g1-reconciliation.schema.json"


class ReconciliationError(ValueError):
    """Invalid, incomplete or integrity-inconsistent reconciliation input."""


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ReconciliationError(f"Cannot read valid JSON from {path}: {exc}") from exc


def _canonical(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _git_blob_sha(raw: bytes) -> str:
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return hashlib.sha1(header + raw).hexdigest()


def _load_inputs(root: Path) -> tuple[dict[str, Any], dict[str, str]]:
    values: dict[str, Any] = {}
    digests: dict[str, str] = {}
    for key, relative in INPUTS.items():
        path = root / relative
        raw = path.read_bytes()
        values[key] = json.loads(raw.decode("utf-8"))
        digests[relative] = _sha256(raw)
    return values, digests


def _validate_baseline_files(root: Path, manifest: dict[str, Any]) -> list[dict[str, str]]:
    results = []
    files = manifest.get("hso_files")
    if not isinstance(files, list) or not files:
        raise ReconciliationError("source baseline manifest must contain hso_files")
    for item in files:
        path = item.get("path")
        expected = item.get("github_blob_sha")
        if not isinstance(path, str) or not isinstance(expected, str) or len(expected) != 40:
            raise ReconciliationError("source baseline contains an invalid path/blob SHA entry")
        try:
            raw = (root / path).read_bytes()
        except OSError as exc:
            raise ReconciliationError(f"source baseline file is unavailable: {path}: {exc}") from exc
        observed = _git_blob_sha(raw)
        if observed != expected:
            raise ReconciliationError(
                f"source baseline drift for {path}: expected Git blob {expected}, observed {observed}"
            )
        results.append({"path": path, "expected_blob_sha": expected, "observed_blob_sha": observed, "status": "MATCH"})
    return results


def _index_unique(items: list[dict[str, Any]], key_name: str, label: str) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for item in items:
        key = item.get(key_name)
        if not isinstance(key, str) or not key.strip():
            raise ReconciliationError(f"{label} contains a record without {key_name}")
        if key in index:
            raise ReconciliationError(f"{label} contains duplicate {key_name}: {key}")
        index[key] = item
    return index


def _validate_inputs(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    catalog = data["plugin_catalog"]
    if catalog.get("schema_version") != "1.0.0":
        raise ReconciliationError("plugin catalog schema_version must be 1.0.0")
    plugins = catalog.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        raise ReconciliationError("plugin catalog must contain a non-empty plugins list")
    plugin_index = _index_unique(plugins, "plugin_key", "plugin catalog")

    repo_items = data["repository_registry"].get("repositories")
    if not isinstance(repo_items, list):
        raise ReconciliationError("repository registry must contain repositories")
    repo_index = _index_unique(repo_items, "repository_id", "repository registry")

    hsar = data["hsar_component_snapshot"]
    if hsar.get("schema_version") != "1.0.0" or hsar.get("source", {}).get("has_more") is not False:
        raise ReconciliationError("HSAR snapshot must be schema v1.0.0 and pagination-complete")
    rows = hsar.get("rows")
    if not isinstance(rows, list) or len(rows) != hsar.get("source", {}).get("retrieved_rows"):
        raise ReconciliationError("HSAR snapshot row_count does not match its retrieved_rows declaration")
    component_index = {}
    for row in rows:
        component_id = row.get("Component ID")
        if not isinstance(component_id, int):
            raise ReconciliationError("HSAR component row has a missing/invalid Component ID")
        if component_id in component_index:
            raise ReconciliationError(f"HSAR snapshot contains duplicate Component ID {component_id}")
        component_index[component_id] = row

    crosswalk = data["identity_crosswalk"].get("mappings")
    if not isinstance(crosswalk, list):
        raise ReconciliationError("identity crosswalk must contain mappings")
    crosswalk_index = _index_unique(crosswalk, "plugin_key", "ASC-HSAR identity crosswalk")
    if set(crosswalk_index) != set(plugin_index):
        missing = sorted(set(plugin_index) - set(crosswalk_index))
        extra = sorted(set(crosswalk_index) - set(plugin_index))
        raise ReconciliationError(
            f"crosswalk must cover exactly the HSO catalog identities; missing={missing}, extra={extra}"
        )
    for item in crosswalk:
        ids = item.get("hsar_component_ids", [])
        related = item.get("related_component_ids", [])
        if not isinstance(ids, list) or not isinstance(related, list):
            raise ReconciliationError(f"crosswalk {item['plugin_key']} has invalid component ID arrays")
        for component_id in ids + related:
            if component_id not in component_index:
                raise ReconciliationError(
                    f"crosswalk {item['plugin_key']} references missing HSAR Component ID {component_id}"
                )

    cap_items = data["runtime_capabilities"].get("capabilities")
    if not isinstance(cap_items, list):
        raise ReconciliationError("runtime capability registry must contain capabilities")
    _index_unique(cap_items, "capability_id", "runtime capability registry")
    return {
        "plugins": plugin_index,
        "repositories": repo_index,
        "hsar_components": {str(k): v for k, v in component_index.items()},
        "crosswalk": crosswalk_index,
        "capabilities": {x["capability_id"]: x for x in cap_items},
    }


def _private_source_index(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    rows = data["private_repository_readback"].get("repositories", [])
    return _index_unique(rows, "repository_id", "private repository readback")


def _descriptor_indexes(data: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    registry = data["descriptor_registry"]
    registered = _index_unique(registry.get("registered_plugins", []), "plugin_key", "descriptor registered_plugins")
    pending = _index_unique(registry.get("pending_hso_registration", []), "plugin_key", "descriptor pending_hso_registration")
    overlap = set(registered) & set(pending)
    if overlap:
        raise ReconciliationError(f"descriptor identity appears in registered and pending arrays: {sorted(overlap)}")
    return registered, pending


def _capability_state(capability_id: str, capabilities: dict[str, dict[str, Any]]) -> dict[str, Any]:
    entry = capabilities.get(capability_id)
    if entry is None:
        return {
            "capability_id": capability_id,
            "registry_state": "NOT_REGISTERED",
            "adapter_id": None,
            "probe_status": "NOT_RUN",
            "host_activation": "NOT_VERIFIED",
            "invocation_status": "NOT_RUN",
        }
    if not entry.get("enabled", False):
        state = "DISABLED"
    elif entry.get("test_only", False):
        state = "TEST_ONLY"
    else:
        state = "REGISTERED_STATIC_ONLY"
    return {
        "capability_id": capability_id,
        "registry_state": state,
        "adapter_id": entry.get("adapter_id"),
        "enabled": entry.get("enabled", False),
        "test_only": entry.get("test_only", False),
        "scope": entry.get("scope"),
        "plugin_key": entry.get("plugin_key"),
        "plugin_source_commit": entry.get("source_commit"),
        "plugin_source_version": entry.get("source_version"),
        "host_probe_status": "NOT_RUN_BY_ASC_G1",
        "host_activation": "NOT_VERIFIED",
        "invocation_status": "NOT_RUN_OR_NOT_READ_BACK",
        "evidence_boundary": "STATIC_REGISTRY_ENTRY_ONLY",
    }


def _component_record(component_id: int, components: dict[str, dict[str, Any]]) -> dict[str, Any]:
    row = components[str(component_id)]
    return {
        "component_id": component_id,
        "component": row.get("Component"),
        "entity_type": row.get("Entity Type"),
        "version": row.get("Version"),
        "source_repository": row.get("Source Repository"),
        "source_branch": row.get("Source Branch"),
        "source_commit_sha": row.get("Source Commit SHA"),
        "source_blob_sha": row.get("Source Blob SHA"),
        "source_path": row.get("Source Path / Symbol"),
        "runtime_status": row.get("Runtime Status"),
        "lifecycle_status": row.get("Lifecycle Status"),
        "implementation_maturity": row.get("Implementation Maturity"),
        "evidence_status": row.get("Evidence Status"),
        "confidence": row.get("Confidence"),
        "registry_url": row.get("url"),
    }


def _version_assessment(plugin: dict[str, Any], component_records: list[dict[str, Any]],
                        private_source: dict[str, Any] | None,
                        hsar_release: dict[str, Any]) -> dict[str, Any]:
    values: list[dict[str, Any]] = []
    if plugin.get("release_version"):
        values.append({"authority": "HSO_PLUGIN_CATALOG", "value": str(plugin["release_version"])})
    if private_source and private_source.get("package_version_observed_in_hsar"):
        values.append({"authority": "HSAR_PRIVATE_SOURCE_READBACK", "value": str(private_source["package_version_observed_in_hsar"])})
    for record in component_records:
        if record.get("version"):
            values.append({"authority": f"HSAR_COMPONENT_{record['component_id']}", "value": str(record["version"])})
    if plugin["plugin_key"] == "hsar":
        observed = hsar_release.get("plugin_creator", {}).get("observed_package_version")
        if observed:
            values.append({"authority": "HSAR_2026_12_03_DIRECTIVE", "value": str(observed)})
    distinct = sorted({x["value"] for x in values})
    if len(distinct) == 0:
        status = "NOT_COMPARABLE"
    elif len(distinct) == 1:
        status = "CONSISTENT_OBSERVED_LABELS"
    else:
        status = "VERSION_DRIFT"
    return {"status": status, "observations": values, "distinct_values": distinct}


def _plugin_reconciliation(
    data: dict[str, Any],
    indexes: dict[str, dict[str, Any]],
    registered_desc: dict[str, dict[str, Any]],
    pending_desc: dict[str, dict[str, Any]],
    private_sources: dict[str, dict[str, Any]],
    route_owners: dict[str, list[str]],
    route_caps_by_plugin: dict[str, list[str]],
) -> list[dict[str, Any]]:
    output = []
    for plugin_key, plugin in indexes["plugins"].items():
        repo_id = plugin.get("source_repository_id")
        repo = indexes["repositories"].get(repo_id) if repo_id else None
        private_source = private_sources.get(plugin_key)
        mapping = indexes["crosswalk"][plugin_key]
        primary_ids = mapping.get("hsar_component_ids", [])
        related_ids = mapping.get("related_component_ids", [])
        component_records = [
            _component_record(component_id, indexes["hsar_components"])
            for component_id in primary_ids + related_ids
        ]
        if repo:
            pin = repo.get("pinned_commit") or repo.get("baseline_commit")
            if repo.get("status") in {"integrated_submodule", "integrated_submodule_private"}:
                lineage_state = "PINNED_SOURCE_RECORD"
            elif repo.get("status") == "private_source_verified":
                lineage_state = "PRIVATE_SOURCE_RECORD"
            elif "candidate" in str(repo.get("status", "")):
                lineage_state = "CANDIDATE_SOURCE_RECORD"
            else:
                lineage_state = "REPOSITORY_RECORD_PRESENT"
        elif private_source:
            pin = private_source.get("exact_commit")
            lineage_state = "PRIVATE_GITHUB_COMMIT_READBACK_NOT_REGISTERED_IN_HSO_REPOSITORY_INDEX"
        else:
            pin = None
            lineage_state = "NO_CANONICAL_REPOSITORY_RECORD"
        desc_state = (
            "REGISTERED_DESCRIPTOR"
            if plugin_key in registered_desc
            else "PENDING_DESCRIPTOR"
            if plugin_key in pending_desc
            else "NO_DESCRIPTOR_RECORD"
        )
        desc = registered_desc.get(plugin_key) or pending_desc.get(plugin_key)
        desc_id_match = None
        if desc and isinstance(desc.get("plugin_creator"), dict):
            desc_id_match = desc["plugin_creator"].get("id") == plugin.get("plugin_creator_id")
        if not mapping.get("hsar_component_ids") and not mapping.get("related_component_ids"):
            hsar_status = mapping["mapping_status"]
        else:
            hsar_status = mapping["mapping_status"]
        output.append({
            "plugin_key": plugin_key,
            "display_name": plugin.get("display_name"),
            "plugin_creator_id": plugin.get("plugin_creator_id"),
            "catalog_source_state": plugin.get("source_state"),
            "catalog_source_repository_id": repo_id,
            "repository_record": ({
                "repository_id": repo_id,
                "full_name": repo.get("full_name"),
                "url": repo.get("url"),
                "visibility": repo.get("visibility"),
                "status": repo.get("status"),
                "pinned_or_baseline_commit": pin,
                "submodule_path": repo.get("submodule_path"),
                "license_status": repo.get("license_status"),
            } if repo else None),
            "source_lineage_state": lineage_state,
            "source_commit_observation": pin,
            "private_repository_readback": ({
                "full_name": private_source.get("full_name"),
                "visibility": private_source.get("visibility"),
                "default_branch": private_source.get("default_branch"),
                "exact_commit": private_source.get("exact_commit"),
                "hsar_component_id": private_source.get("hsar_component_id"),
                "invocation_status": private_source.get("invocation_status"),
            } if private_source else None),
            "hsar_mapping_status": hsar_status,
            "hsar_component_records": component_records,
            "catalog_release_version": plugin.get("release_version"),
            "version_assessment": _version_assessment(
                plugin, component_records, private_source, data["hsar_release_directive"]
            ),
            "descriptor_state": desc_state,
            "descriptor_plugin_creator_id_match": desc_id_match,
            "descriptor_package_version": (desc.get("plugin_creator", {}) or {}).get("version") if desc else None,
            "route_task_types": route_owners.get(plugin_key, []),
            "required_capabilities_for_routes": sorted(set(route_caps_by_plugin.get(plugin_key, []))),
            "host_activation_state": "NOT_VERIFIED_BY_G1",
            "invocation_state": "NOT_RUN_OR_NOT_READ_BACK",
            "rights_state": (
                repo.get("license_status", "NOT_ASSESSED") if repo
                else "HOLD_OR_NOT_ASSESSED" if private_source
                else "NOT_ASSESSED"
            ),
        })
    return output


def build_reconciliation(root: Path = ROOT) -> dict[str, Any]:
    data, digests = _load_inputs(root)
    baseline_results = _validate_baseline_files(root, data["source_baseline_manifest"])
    indexes = _validate_inputs(data)
    registered_desc, pending_desc = _descriptor_indexes(data)

    routes = data["routing_policy"].get("task_types", {})
    route_owners: dict[str, list[str]] = {}
    route_caps_by_plugin: dict[str, list[str]] = {}
    for task_type, route in routes.items():
        for owner in [route.get("primary_owner")] + route.get("supporting_specialists", []):
            if isinstance(owner, str) and owner in indexes["plugins"]:
                route_owners.setdefault(owner, []).append(task_type)
                route_caps_by_plugin.setdefault(owner, []).extend(route.get("required_capabilities", []))

    plugin_rows = _plugin_reconciliation(
        data, indexes, registered_desc, pending_desc,
        _private_source_index(data), route_owners, route_caps_by_plugin,
    )
    cap_index = indexes["capabilities"]
    expected_capabilities = sorted({
        capability
        for route in routes.values()
        for capability in route.get("required_capabilities", [])
    })
    capability_rows = [
        _capability_state(capability_id, cap_index)
        for capability_id in sorted(set(expected_capabilities) | set(cap_index))
    ]
    route_rows = []
    for task_type, route in sorted(routes.items()):
        checks = [_capability_state(cap, cap_index) for cap in route.get("required_capabilities", [])]
        missing = [x["capability_id"] for x in checks if x["registry_state"] == "NOT_REGISTERED"]
        route_rows.append({
            "task_type": task_type,
            "rule_id": route.get("rule_id"),
            "primary_owner": route.get("primary_owner"),
            "supporting_specialists": route.get("supporting_specialists", []),
            "action_id": route.get("action_id"),
            "required_capabilities": route.get("required_capabilities", []),
            "capability_checks": checks,
            "route_disposition": "CAPABILITY_GAP" if missing else "STATIC_REGISTRATION_ONLY_HOST_PROBE_REQUIRED",
            "missing_capabilities": missing,
            "dispatch_authorized": False,
        })

    hsar_rows = data["hsar_component_snapshot"]["rows"]
    hsar_entities = Counter(row.get("Entity Type", "UNKNOWN") for row in hsar_rows)
    hsar_runtime = Counter(row.get("Runtime Status", "UNKNOWN") for row in hsar_rows)
    hsar_evidence = Counter(row.get("Evidence Status", "UNKNOWN") for row in hsar_rows)
    hsar_source_repo_count = sum(bool(row.get("Source Repository")) for row in hsar_rows)
    hsar_source_commit_count = sum(bool(row.get("Source Commit SHA")) for row in hsar_rows)
    hsar_source_blob_count = sum(bool(row.get("Source Blob SHA")) for row in hsar_rows)

    catalog_plugins = data["plugin_catalog"]["plugins"]
    descriptor_keys = set(registered_desc) | set(pending_desc)
    catalog_keys = {x["plugin_key"] for x in catalog_plugins}
    desc_ids_mismatch = [
        key for key in sorted(catalog_keys & descriptor_keys)
        if (registered_desc.get(key) or pending_desc.get(key)).get("plugin_creator", {}).get("id")
        != indexes["plugins"][key].get("plugin_creator_id")
    ]
    descriptor_baseline = data["descriptor_registry"].get("hso_catalog_baseline", {})
    descriptor_report = {
        "audit_date": data["descriptor_registry"].get("audit_date"),
        "descriptor_catalog_revision": descriptor_baseline.get("revision"),
        "descriptor_baseline_registered_count": descriptor_baseline.get("registered_plugin_count"),
        "descriptor_registered_count": len(registered_desc),
        "descriptor_pending_count": len(pending_desc),
        "descriptor_union_count": len(descriptor_keys),
        "hso_catalog_count": len(catalog_keys),
        "catalog_keys_missing_from_descriptor": sorted(catalog_keys - descriptor_keys),
        "descriptor_keys_missing_from_catalog": sorted(descriptor_keys - catalog_keys),
        "plugin_creator_id_mismatches": desc_ids_mismatch,
        "disposition": (
            "IDENTITY_SET_RECONCILED_WITH_BASELINE_DRIFT"
            if not (catalog_keys ^ descriptor_keys) and not desc_ids_mismatch
            else "IDENTITY_SET_MISMATCH_REQUIRES_RECONCILIATION"
        ),
    }

    source_state_counts = dict(Counter(p.get("source_state", "UNKNOWN") for p in catalog_plugins))
    hsar_mapping_counts = dict(Counter(p["hsar_mapping_status"] for p in plugin_rows))
    source_lineage_counts = dict(Counter(p["source_lineage_state"] for p in plugin_rows))
    route_blockers = sum(len(x["missing_capabilities"]) for x in route_rows)
    hsar_release = data["hsar_release_directive"]
    hsar_root = indexes["hsar_components"].get("1", {})
    hsar_analytics = indexes["hsar_components"].get("42", {})
    hsar_lineage = indexes["hsar_components"].get("46", {})
    package_version = hsar_release.get("plugin_creator", {}).get("observed_package_version")
    hsar_release_lineage = hsar_release.get("lineage", {})

    blockers: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    if not hsar_release_lineage.get("canonical_source_repository") or hsar_release_lineage.get("canonical_source_repository") == "BLOCKED_NOT_ESTABLISHED":
        blockers.append({
            "code": "HSAR_CANONICAL_SOURCE_NOT_ESTABLISHED",
            "scope": "hsar.package",
            "details": "HSAR 0.6.8 directive reports no established canonical source repository or release-producing source commit.",
        })
    if hsar_release_lineage.get("package_inventory_paths") != "COMPLETE":
        blockers.append({
            "code": "HSAR_PACKAGE_INVENTORY_NOT_RECONCILED",
            "scope": "hsar.release.0.6.8",
            "details": "The directive reports 173 package entries, but the exact path inventory, file SHA-256 values and archive digest are not computed/reconciled.",
        })
    hsar_catalog_version = next((p.get("release_version") for p in data["plugin_catalog"]["plugins"] if p["plugin_key"] == "hsar"), None)
    hsar_version_observations = {
        str(value) for value in [
            hsar_catalog_version,
            hsar_root.get("Version"),
            package_version,
            hsar_analytics.get("Version"),
            hsar_lineage.get("Version"),
        ] if value is not None
    }
    if len(hsar_version_observations) > 1:
        blockers.append({
            "code": "HSAR_VERSION_METADATA_DRIFT",
            "scope": "hsar.identity",
            "details": (
                f"Observed HSAR versions conflict: HSO catalog={next((p.get('release_version') for p in catalog_plugins if p['plugin_key']=='hsar'), None)}, "
                f"HSAR Component Registry={hsar_root.get('Version')}, "
                f"HSAR 0.6.8 directive={package_version}, "
                f"Analytics orchestrator component={hsar_analytics.get('Version')}, "
                f"Source Lineage component={hsar_lineage.get('Version')}."
            ),
        })
    if descriptor_report["catalog_keys_missing_from_descriptor"] or descriptor_report["descriptor_keys_missing_from_catalog"] or desc_ids_mismatch:
        blockers.append({
            "code": "PLUGIN_DESCRIPTOR_IDENTITY_DRIFT",
            "scope": "hso.plugin_catalog",
            "details": "The descriptor and plugin catalog identity sets or Plugin Creator IDs do not reconcile exactly.",
        })
    if descriptor_baseline.get("registered_plugin_count") != len(catalog_plugins):
        warnings.append({
            "code": "PLUGIN_DESCRIPTOR_BASELINE_STALE",
            "scope": "hso.plugin_descriptor_registry",
            "details": f"Descriptor baseline records {descriptor_baseline.get('registered_plugin_count')} registered identities while the current HSO catalog contains {len(catalog_plugins)}.",
        })
    if any(item["source_lineage_state"] == "PRIVATE_GITHUB_COMMIT_READBACK_NOT_REGISTERED_IN_HSO_REPOSITORY_INDEX" for item in plugin_rows):
        warnings.append({
            "code": "PRIVATE_SOURCE_POINTERS_NOT_RECONCILED",
            "scope": "hso.repositories",
            "details": "At least one private repository commit is confirmed by GitHub and HSAR, but is missing from the HSO repository registry or plugin source_repository_id mapping.",
        })
    if hsar_rows and (hsar_source_repo_count < len(hsar_rows) or hsar_source_commit_count < len(hsar_rows) or hsar_source_blob_count < len(hsar_rows)):
        warnings.append({
            "code": "HSAR_COMPONENT_LINEAGE_FIELDS_INCOMPLETE",
            "scope": "hsar.component_registry",
            "details": f"Across {len(hsar_rows)} records, {hsar_source_repo_count} include a source repository, {hsar_source_commit_count} a source commit and {hsar_source_blob_count} a source blob SHA.",
        })
    if route_blockers:
        warnings.append({
            "code": "SPECIALIST_ROUTE_CAPABILITY_GAPS",
            "scope": "hso.routing_policy",
            "details": f"{route_blockers} route-capability references are not registered in the current capability registry. This is a discovery finding for G2/G3; no route is enabled by ASC-G1.",
        })
    if any(x["mapping_status"] in {"NO_COMPONENT_RECORD_IN_SNAPSHOT", "SPECIALIST_CONTRACT_ROLE_ONLY"} for x in data["identity_crosswalk"]["mappings"]):
        warnings.append({
            "code": "HSAR_COMPONENT_COVERAGE_GAPS_EXPLICIT",
            "scope": "hsar.identity_crosswalk",
            "details": f"HSAR crosswalk states are explicit: {hsar_mapping_counts}. Missing component rows are not interpreted as unused or disposable capabilities.",
        })

    descriptor_summary = descriptor_report
    result = {
        "schema_version": "1.0.0",
        "reconciliation_id": "ASC-G1-RECON-" + data["source_baseline_manifest"]["snapshot_date"],
        "gate": "ASC-G1",
        "disposition": "RECONCILED_WITH_BLOCKERS" if blockers else "RECONCILED_WITH_WARNINGS",
        "mode": "READ_ONLY_RECONCILIATION",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "source_baseline": {
            "hso_repository": data["source_baseline_manifest"]["hso_repository"],
            "hso_main_commit": data["source_baseline_manifest"]["hso_commit"],
            "hsmart_repository": data["source_baseline_manifest"]["hsmart_reference"]["repository"],
            "hsmart_main_commit": data["source_baseline_manifest"]["hsmart_reference"]["commit"],
            "hsar_registry_snapshot_date": data["hsar_component_snapshot"]["snapshot_date"],
            "hsar_registry_record_count": len(hsar_rows),
            "baseline_files_verified": baseline_results,
            "g0_dependency": data["source_baseline_manifest"]["g0_dependency"],
        },
        "input_digests": digests,
        "summary": {
            "hso_plugin_identities": len(catalog_plugins),
            "hso_repository_records": len(data["repository_registry"]["repositories"]),
            "hsar_component_records": len(hsar_rows),
            "hsar_entity_type_counts": dict(hsar_entities),
            "plugin_source_state_counts": source_state_counts,
            "plugin_source_lineage_state_counts": source_lineage_counts,
            "hsar_identity_mapping_counts": hsar_mapping_counts,
            "descriptor_identity_disposition": descriptor_report["disposition"],
            "registered_runtime_capability_records": len(data["runtime_capabilities"]["capabilities"]),
            "distinct_route_capability_references": len(expected_capabilities),
            "route_capability_references_not_registered": route_blockers,
            "blocker_count": len(blockers),
            "warning_count": len(warnings),
            "gate_acceptance": "BLOCKED_NOT_ACCEPTED" if blockers else "NOT_INDEPENDENTLY_ACCEPTED",
        },
        "plugin_reconciliation": plugin_rows,
        "hsar_component_summary": {
            "record_count": len(hsar_rows),
            "entity_type_counts": dict(hsar_entities),
            "runtime_status_counts": dict(hsar_runtime),
            "evidence_status_counts": dict(hsar_evidence),
            "records_with_source_repository": hsar_source_repo_count,
            "records_with_source_commit": hsar_source_commit_count,
            "records_with_source_blob_sha": hsar_source_blob_count,
            "selected_component_records": {
                "hsar_parent": _component_record(1, indexes["hsar_components"]),
                "hsar_data_analytics_orchestrator": _component_record(42, indexes["hsar_components"]),
                "hsar_source_lineage": _component_record(46, indexes["hsar_components"]),
            },
            "release_0_6_8_lineage": {
                "observed_package_version": package_version,
                "observed_release_id": hsar_release.get("plugin_creator", {}).get("observed_release_id"),
                "reported_file_entry_count": hsar_release.get("plugin_creator", {}).get("observed_file_entry_count"),
                "canonical_source_repository": hsar_release_lineage.get("canonical_source_repository"),
                "exact_source_commit": hsar_release_lineage.get("exact_source_commit"),
                "source_tree_digest": hsar_release_lineage.get("source_tree_digest"),
                "package_archive_sha256": hsar_release_lineage.get("package_archive_sha256"),
                "rights_license": hsar_release_lineage.get("rights_license"),
                "source_package_parity": hsar_release_lineage.get("source_package_parity"),
            },
        },
        "descriptor_reconciliation": descriptor_summary,
        "capability_reconciliation": capability_rows,
        "route_reconciliation": route_rows,
        "blockers": blockers,
        "warnings": warnings,
        "promotion_invariants": {
            "host_activation_promoted": False,
            "invocation_promoted": False,
            "capability_verified_promoted": False,
            "approval_granted": False,
            "repository_written": False,
            "notion_written": False,
        },
    }
    schema = _read_json(root / "contracts" / "hso-asc-g1-reconciliation.schema.json")
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(result), key=lambda e: tuple(str(x) for x in e.absolute_path))
    if errors:
        detail = "; ".join(
            f"{'.'.join(str(x) for x in e.absolute_path) or '$'}: {e.message}"
            for e in errors[:20]
        )
        raise ReconciliationError("report schema validation failed: " + detail)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only ASC-G1 reconciliation of HSAR, HSO catalog, source lineage and capability identities."
    )
    parser.add_argument("--output", type=Path, help="Write the report to a separate JSON file")
    args = parser.parse_args(argv)
    try:
        report = build_reconciliation()
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
        return 0
    except (ReconciliationError, OSError, KeyError, TypeError) as exc:
        print(f"ASC-G1 ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
