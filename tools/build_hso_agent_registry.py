#!/usr/bin/env python3
"""Build the source-referenced HSO Agent Registry projection.

This is a deterministic, read-only projection of canonical HSO registries.
It never grants permissions and never declares an agent callable from catalog presence.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_CATALOG = Path("catalog/plugins.json")
REPOSITORY_REGISTRY = Path("catalog/repositories.json")
DESCRIPTOR_REGISTRY = Path("catalog/plugin-descriptor-registry.json")
RUNTIME_CAPABILITIES = Path("catalog/hso-runtime-capabilities.json")
EXECUTION_POLICY = Path("governance/hso-execution-policy.json")
OUTPUT = ROOT / "catalog" / "hso-agent-registry.json"
AUTHORITY_ORDER = {"S0": 0, "S1": 1, "S2": 2, "S3": 3, "S4": 4, "S5": 5}


def load_json(root: Path, relative_path: Path) -> dict[str, Any]:
    path = root / relative_path
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load {relative_path}: {exc}") from exc


def permission_profile(capability_ids, actions, *, human_authority=False):
    if human_authority:
        return {
            "state": "HUMAN_GOVERNANCE_AUTHORITY",
            "policy_path": None,
            "action_refs": [],
            "minimum_authority_levels": [],
            "approval_required": False,
            "allowed_environments": [],
        }
    if not capability_ids:
        return {
            "state": "DENY_BY_DEFAULT",
            "policy_path": str(EXECUTION_POLICY),
            "action_refs": [],
            "minimum_authority_levels": [],
            "approval_required": False,
            "allowed_environments": [],
        }
    missing = sorted(set(capability_ids) - set(actions))
    if missing:
        raise ValueError("Runtime capabilities lack exact action policy records: " + ", ".join(missing))
    rows = [actions[action_id] for action_id in sorted(set(capability_ids))]
    levels = sorted({row["minimum_authority"] for row in rows}, key=lambda value: AUTHORITY_ORDER[value])
    environments = sorted({value for row in rows for value in row["allowed_environments"]})
    state = "TEST_ONLY" if all(row.get("test_only") is True for row in rows) else "POLICY_BOUND"
    return {
        "state": state,
        "policy_path": str(EXECUTION_POLICY),
        "action_refs": sorted(set(capability_ids)),
        "minimum_authority_levels": levels,
        "approval_required": any(row.get("approval_required") is True for row in rows),
        "allowed_environments": environments,
    }


def execution_profile(capabilities, *, not_applicable=False):
    if not_applicable:
        return {
            "dispatch_eligibility": "NOT_APPLICABLE",
            "qualification_status": "NOT_APPLICABLE",
            "capability_probe_required": False,
            "reason": "This is a human authority or control-plane component, not an invokable specialist.",
            "qualification_evidence": [],
        }
    if not capabilities:
        return {
            "dispatch_eligibility": "NOT_CONFIGURED",
            "qualification_status": "NOT_CHECKED",
            "capability_probe_required": False,
            "reason": "No exact runtime capability is registered. Catalog identity does not establish callability.",
            "qualification_evidence": [],
        }
    if any(item.get("enabled") is not True for item in capabilities):
        eligibility, qualification, reason, probe = (
            "BLOCKED", "BLOCKED", "At least one linked runtime capability is disabled.", False
        )
    elif all(item.get("test_only") is True for item in capabilities):
        eligibility, qualification, reason, probe = (
            "TEST_ONLY", "TEST_ONLY", "All linked capabilities are explicitly test-only.", False
        )
    else:
        eligibility, qualification, reason, probe = (
            "REQUIRES_RUNTIME_PROBE",
            "NOT_QUALIFIED",
            "A capability binding exists, but exact-host qualification and a current invocation receipt are absent.",
            True,
        )
    return {
        "dispatch_eligibility": eligibility,
        "qualification_status": qualification,
        "capability_probe_required": probe,
        "reason": reason,
        "qualification_evidence": [],
    }


def source_binding(repository_id, repositories):
    if repository_id is None:
        return None
    repository = repositories.get(repository_id)
    if repository is None:
        raise ValueError(f"Plugin references unknown source_repository_id: {repository_id}")
    return {
        "repository_id": repository_id,
        "full_name": repository["full_name"],
        "visibility": repository.get("visibility") or "unknown",
        "status": repository.get("status") or "unknown",
        "pinned_commit": repository.get("pinned_commit"),
        "submodule_path": repository.get("submodule_path"),
        "package_version": repository.get("package_version"),
    }


def version_reconciliation(plugin, descriptor, repository):
    catalog_version = plugin.get("release_version")
    descriptor_version = descriptor.get("plugin_creator", {}).get("version") if descriptor else None
    repository_version = repository.get("package_version") if repository else None
    observed = {
        value for value in (catalog_version, descriptor_version, repository_version)
        if isinstance(value, str) and value.strip()
    }
    if len(observed) < 2:
        status = "NOT_COMPARABLE"
    elif len(observed) > 1:
        status = "DRIFT_DETECTED"
    else:
        status = "MATCH"
    return {
        "status": status,
        "catalog_release_version": catalog_version,
        "descriptor_plugin_creator_version": descriptor_version,
        "repository_package_version": repository_version,
        "version_authority": plugin.get("version_authority", "NOT_ESTABLISHED"),
    }


def build_registry(root: Path = ROOT) -> dict[str, Any]:
    catalog = load_json(root, PLUGIN_CATALOG)
    repository_doc = load_json(root, REPOSITORY_REGISTRY)
    descriptor_doc = load_json(root, DESCRIPTOR_REGISTRY)
    runtime_doc = load_json(root, RUNTIME_CAPABILITIES)
    policy_doc = load_json(root, EXECUTION_POLICY)

    plugins = catalog.get("plugins")
    repositories_list = repository_doc.get("repositories")
    descriptors_list = descriptor_doc.get("registered_plugins")
    pending_list = descriptor_doc.get("pending_hso_registration")
    capabilities = runtime_doc.get("capabilities")
    actions = policy_doc.get("actions")
    if not isinstance(plugins, list) or not isinstance(repositories_list, list):
        raise ValueError("Plugin and repository registries must expose arrays")
    if not isinstance(descriptors_list, list) or not isinstance(pending_list, list):
        raise ValueError("Descriptor registry must expose registered and pending arrays")
    if not isinstance(capabilities, list) or not isinstance(actions, dict):
        raise ValueError("Runtime capabilities or execution policy has an invalid shape")

    plugin_keys = [item.get("plugin_key") for item in plugins]
    if None in plugin_keys or len(plugin_keys) != len(set(plugin_keys)):
        raise ValueError("Plugin catalog contains missing or duplicate plugin_key values")
    repository_map = {item["repository_id"]: item for item in repositories_list}
    descriptor_map = {item["plugin_key"]: item for item in descriptors_list}
    if len(repository_map) != len(repositories_list):
        raise ValueError("Repository registry contains duplicate repository_id values")
    if len(descriptor_map) != len(descriptors_list):
        raise ValueError("Descriptor registry contains duplicate plugin_key values")

    capability_ids = [item.get("capability_id") for item in capabilities]
    if None in capability_ids or len(capability_ids) != len(set(capability_ids)):
        raise ValueError("Runtime capability registry contains missing or duplicate capability_id values")

    capabilities_by_plugin = {}
    for capability in capabilities:
        plugin_key = capability.get("plugin_key")
        if plugin_key is not None:
            if plugin_key not in set(plugin_keys):
                raise ValueError(f"Runtime capability references unknown plugin_key: {plugin_key}")
            capabilities_by_plugin.setdefault(plugin_key, []).append(capability)

    subjects = []
    for plugin in plugins:
        plugin_key = plugin["plugin_key"]
        descriptor = descriptor_map.get(plugin_key)
        repository_id = plugin.get("source_repository_id")
        repository = repository_map.get(repository_id) if repository_id else None
        linked = capabilities_by_plugin.get(plugin_key, [])
        linked_ids = sorted(item["capability_id"] for item in linked)

        if descriptor is None:
            descriptor_binding = {
                "record_present": False,
                "identity_match_status": "NO_DESCRIPTOR_RECORD",
                "hsar_registration_status": "NO_DESCRIPTOR_RECORD",
                "proposed_superhead_id": None,
            }
        else:
            creator = descriptor.get("plugin_creator", {})
            identity_match = "MATCH" if creator.get("id") == plugin.get("plugin_creator_id") else "MISMATCH"
            hsar = descriptor.get("hsar", {})
            hsar_status = hsar.get("registration_status", "NOT_RECORDED")
            if identity_match == "MISMATCH":
                hsar_status = "IDENTITY_MISMATCH:" + hsar_status
            descriptor_binding = {
                "record_present": True,
                "identity_match_status": identity_match,
                "hsar_registration_status": hsar_status,
                "proposed_superhead_id": hsar.get("proposed_superhead_id"),
            }

        subjects.append({
            "subject_id": "plugin:" + plugin_key,
            "subject_kind": "PLUGIN_SPECIALIST",
            "display_name": plugin["display_name"],
            "identity_status": "REGISTERED_IN_CATALOG",
            "identity_source": {
                "source_file": str(PLUGIN_CATALOG),
                "source_key": "plugin_key",
                "source_value": plugin_key,
                "authority": "HSO_PLUGIN_CATALOG",
            },
            "catalog_source_state": plugin.get("source_state"),
            "catalog_source_repository_id": repository_id,
            "distribution_status": plugin.get("distribution_status"),
            "source_binding": source_binding(repository_id, repository_map),
            "descriptor_binding": descriptor_binding,
            "version_reconciliation": version_reconciliation(plugin, descriptor, repository),
            "capability_refs": linked_ids,
            "execution_profile": execution_profile(linked),
            "permission_profile": permission_profile(linked_ids, actions),
            "health_state": "NOT_PROBED",
        })

    capabilities_by_adapter = {}
    for capability in capabilities:
        adapter_id = capability.get("adapter_id")
        if not isinstance(adapter_id, str) or not adapter_id:
            raise ValueError("Every runtime capability must have a non-empty adapter_id")
        capabilities_by_adapter.setdefault(adapter_id, []).append(capability)

    for adapter_id in sorted(capabilities_by_adapter):
        linked = capabilities_by_adapter[adapter_id]
        linked_ids = sorted(item["capability_id"] for item in linked)
        subjects.append({
            "subject_id": "adapter:" + adapter_id,
            "subject_kind": "EXECUTION_ADAPTER",
            "display_name": adapter_id,
            "identity_status": "REGISTERED_RUNTIME_ADAPTER",
            "identity_source": {
                "source_file": str(RUNTIME_CAPABILITIES),
                "source_key": "adapter_id",
                "source_value": adapter_id,
                "authority": "HSO_RUNTIME_CAPABILITY_REGISTRY",
            },
            "catalog_source_state": None,
            "catalog_source_repository_id": None,
            "distribution_status": None,
            "source_binding": None,
            "descriptor_binding": None,
            "version_reconciliation": {
                "status": "NOT_COMPARABLE",
                "catalog_release_version": None,
                "descriptor_plugin_creator_version": None,
                "repository_package_version": None,
                "version_authority": "ADAPTER_VERSION_NOT_DECLARED_IN_RUNTIME_CAPABILITY_REGISTRY",
            },
            "capability_refs": linked_ids,
            "execution_profile": execution_profile(linked),
            "permission_profile": permission_profile(linked_ids, actions),
            "health_state": "NOT_PROBED",
        })

    subjects.append({
        "subject_id": "engine:hso-super-orchestrator",
        "subject_kind": "ORCHESTRATOR_RUNTIME",
        "display_name": "HSO Super-Orchestrator Runtime",
        "identity_status": "REGISTERED_RUNTIME_ENGINE",
        "identity_source": {
            "source_file": "tools/hso_super_orchestrator.py",
            "source_key": "runtime_component",
            "source_value": "hso-super-orchestrator",
            "authority": "HSO_PARENT_REPOSITORY",
        },
        "catalog_source_state": None,
        "catalog_source_repository_id": None,
        "distribution_status": None,
        "source_binding": None,
        "descriptor_binding": None,
        "version_reconciliation": {
            "status": "NOT_COMPARABLE",
            "catalog_release_version": None,
            "descriptor_plugin_creator_version": None,
            "repository_package_version": None,
            "version_authority": "ENGINE_BUILD_VERSION_NOT_DECLARED",
        },
        "capability_refs": [],
        "execution_profile": execution_profile([], not_applicable=True),
        "permission_profile": {
            "state": "NOT_APPLICABLE",
            "policy_path": str(EXECUTION_POLICY),
            "action_refs": [],
            "minimum_authority_levels": [],
            "approval_required": False,
            "allowed_environments": [],
        },
        "health_state": "NOT_PROBED",
    })

    subjects.append({
        "subject_id": "authority:GOV-01",
        "subject_kind": "HUMAN_AUTHORITY",
        "display_name": "GOV-01 — Sole Human Approval Authority",
        "identity_status": "DECLARED_GOVERNANCE_ROLE",
        "identity_source": {
            "source_file": "Notion/HSO Decision & Change Log",
            "source_key": "Canonical Record ID",
            "source_value": "HSO-DC-0004",
            "authority": "HSO_GOVERNANCE_REGISTRY",
        },
        "catalog_source_state": None,
        "catalog_source_repository_id": None,
        "distribution_status": None,
        "source_binding": None,
        "descriptor_binding": None,
        "version_reconciliation": {
            "status": "NOT_COMPARABLE",
            "catalog_release_version": None,
            "descriptor_plugin_creator_version": None,
            "repository_package_version": None,
            "version_authority": "HUMAN_GOVERNANCE_ROLE_NOT_VERSIONED",
        },
        "capability_refs": [],
        "execution_profile": execution_profile([], not_applicable=True),
        "permission_profile": permission_profile([], actions, human_authority=True),
        "health_state": "NOT_APPLICABLE",
    })

    pending_descriptor_records = []
    for pending in pending_list:
        creator = pending.get("plugin_creator", {})
        hsar = pending.get("hsar", {})
        plugin_key = pending["plugin_key"]
        pending_descriptor_records.append({
            "subject_id": "pending-descriptor:" + plugin_key,
            "plugin_key": plugin_key,
            "display_name": pending["display_name"],
            "hso_catalog_status": pending.get("hso_catalog_status", "NOT_REGISTERED"),
            "plugin_creator_id": creator["id"],
            "plugin_creator_version": creator["version"],
            "hsar_registration_status": hsar.get("registration_status", "NOT_RECORDED"),
            "plugin_catalog_overlap_status": "MATCHES_CATALOG_IDENTITY" if plugin_key in set(plugin_keys) else "NOT_IN_PLUGIN_CATALOG",
        })

    return {
        "schema_version": "1.0.0",
        "registry_id": "hso-agent-registry",
        "contract_binding": {
            "contract_id": "HSO-AVO-CC-001",
            "adr_id": "HSO-ADR-AVO-001",
            "version": "1.0.0",
            "approved_sha256": "982993bf1048adee582d796d989f1d040be94e051994681d78264d609da713b7",
        },
        "generation_mode": "DERIVED_READ_ONLY_PROJECTION",
        "sources": {
            "plugin_catalog": str(PLUGIN_CATALOG),
            "repository_registry": str(REPOSITORY_REGISTRY),
            "descriptor_registry": str(DESCRIPTOR_REGISTRY),
            "runtime_capability_registry": str(RUNTIME_CAPABILITIES),
            "execution_policy": str(EXECUTION_POLICY),
        },
        "source_baseline": {
            "plugin_catalog_revision": catalog["catalog_revision"],
            "expected_plugin_count": catalog["expected_plugin_count"],
            "descriptor_registry_baseline": descriptor_doc["hso_catalog_baseline"]["revision"],
            "descriptor_registered_count": len(descriptors_list),
            "descriptor_pending_count": len(pending_list),
            "runtime_capability_schema_version": runtime_doc["schema_version"],
            "repository_inventory_date": repository_doc["last_inventory_date"],
        },
        "counts": {
            "plugin_subjects": len(plugins),
            "execution_adapters": len(capabilities_by_adapter),
            "orchestrator_runtimes": 1,
            "human_authorities": 1,
            "runtime_capabilities": len(capabilities),
            "pending_descriptor_records": len(pending_descriptor_records),
        },
        "subjects": subjects,
        "pending_descriptor_records": pending_descriptor_records,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        registry = build_registry()
        rendered = json.dumps(registry, ensure_ascii=False, indent=2) + "\n"
        if args.check:
            if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != rendered:
                raise ValueError(
                    "catalog/hso-agent-registry.json is stale or missing; run "
                    "python tools/build_hso_agent_registry.py and review the diff"
                )
            print(
                "HSO Agent Registry projection is current: "
                f"{registry['counts']['plugin_subjects']} plugin identities, "
                f"{registry['counts']['execution_adapters']} adapters, "
                f"{registry['counts']['pending_descriptor_records']} pending descriptor records."
            )
            return 0
        OUTPUT.write_text(rendered, encoding="utf-8")
        print(f"Wrote {OUTPUT.relative_to(ROOT)}")
        return 0
    except (KeyError, TypeError, ValueError) as exc:
        print(f"HSO Agent Registry build failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
