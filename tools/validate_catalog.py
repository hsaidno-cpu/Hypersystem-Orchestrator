#!/usr/bin/env python3
"""Validate the Hypersystem Orchestrator ecosystem catalog using stdlib only."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog" / "plugins.json"
REPOSITORIES_PATH = ROOT / "catalog" / "repositories.json"
ENGINEERING_COMPONENTS_PATH = ROOT / "catalog" / "engineering-components.json"
GITMODULES_PATH = ROOT / ".gitmodules"
PLUGIN_CREATOR_RELEASE_ID_PATTERN = re.compile(r"(?:pluginrel|splugrel)_[A-Za-z0-9]+")


def fail(message: str) -> None:
    raise ValueError(message)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        fail(f"Required file is missing: {path.relative_to(ROOT)}")
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON in {path.relative_to(ROOT)} at line {exc.lineno}: {exc.msg}")


def parse_submodules(path: Path):
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    result = {}
    sections = re.split(r"(?m)^\[submodule\s+\"([^\"]+)\"\]\s*$", text)
    for index in range(1, len(sections), 2):
        name = sections[index]
        body = sections[index + 1]
        values = dict(re.findall(r"(?m)^\s*(path|url)\s*=\s*(.+?)\s*$", body))
        if "path" not in values or "url" not in values:
            fail(f"Submodule section '{name}' must define path and url")
        if values["path"] in result:
            fail(f"Duplicate submodule path: {values['path']}")
        result[values["path"]] = {"name": name, "url": values["url"]}
    return result


def validate():
    catalog = load_json(CATALOG_PATH)
    repo_doc = load_json(REPOSITORIES_PATH)
    engineering_doc = load_json(ENGINEERING_COMPONENTS_PATH)
    plugins = catalog.get("plugins")
    repositories = repo_doc.get("repositories")
    engineering_components = engineering_doc.get("components")

    if not isinstance(plugins, list) or not isinstance(repositories, list):
        fail("Catalog plugins and repositories must both be arrays")
    if not isinstance(engineering_components, list):
        fail("Engineering component catalog components must be an array")
    if len(plugins) != catalog.get("expected_plugin_count"):
        fail(f"Expected {catalog.get('expected_plugin_count')} plugin records, found {len(plugins)}")

    plugin_keys = [p.get("plugin_key") for p in plugins]
    plugin_ids = [p.get("plugin_creator_id") for p in plugins]
    repo_ids = [r.get("repository_id") for r in repositories]

    if len(plugin_keys) != len(set(plugin_keys)):
        fail("Duplicate plugin_key detected")
    if len(plugin_ids) != len(set(plugin_ids)):
        fail("Duplicate plugin_creator_id detected")
    if len(repo_ids) != len(set(repo_ids)):
        fail("Duplicate repository_id detected")

    plugin_key_set = set(plugin_keys)
    repo_id_set = set(repo_ids)
    source_states = {
        "integrated_submodule",
        "candidate_repository",
        "pending_repository",
        "private_repository_source",
        "canonical_redirect",
    }

    for plugin in plugins:
        key = plugin.get("plugin_key", "<missing>")
        required = [
            "display_name", "plugin_creator_id", "primary_domain", "purpose",
            "responsibility_owner", "boundary", "source_state",
            "version_evidence", "related_plugins", "source_classification",
            "instruction_snapshot_path", "instruction_capture_date",
            "instruction_source_authority",
        ]
        for field in required:
            if not plugin.get(field):
                fail(f"{key}: required field '{field}' is empty")
        if plugin.get("source_state") not in source_states:
            fail(f"{key}: unsupported source_state '{plugin.get('source_state')}'")
        repo_id = plugin.get("source_repository_id")
        state = plugin.get("source_state")
        if repo_id is not None and repo_id not in repo_id_set:
            fail(f"{key}: source repository '{repo_id}' is not registered")
        if state == "pending_repository" and repo_id is not None:
            fail(f"{key}: pending_repository must not claim a source repository")
        if state == "candidate_repository":
            repo = next(r for r in repositories if r["repository_id"] == repo_id)
            if repo.get("status") != "candidate_not_integrated":
                fail(f"{key}: candidate source must be marked candidate_not_integrated")
        if state == "integrated_submodule":
            repo = next(r for r in repositories if r["repository_id"] == repo_id)
            if repo.get("status") not in {"integrated_submodule", "integrated_submodule_private"}:
                fail(f"{key}: integrated plugin repository is not marked integrated")
            if not repo.get("submodule_path") or not repo.get("pinned_commit"):
                fail(f"{key}: integrated source requires submodule_path and pinned_commit")
        if state == "canonical_redirect":
            alias = plugin.get("alias_of")
            if alias not in plugin_key_set:
                fail(f"{key}: canonical redirect must point to a registered alias_of target")
            if alias == key:
                fail(f"{key}: alias cannot point to itself")
        if state == "private_repository_source":
            repo = next((r for r in repositories if r["repository_id"] == repo_id), None)
            if repo is None:
                fail(f"{key}: private source repository is not registered")
            if repo.get("status") != "private_source_verified" or repo.get("visibility") != "private":
                fail(f"{key}: private repository source must be registered and verified as private")
            if not re.fullmatch(r"[0-9a-f]{40}", repo.get("pinned_commit", "")):
                fail(f"{key}: private source requires a pinned 40-character commit")
            if repo.get("package_version") != plugin.get("repository_version"):
                fail(f"{key}: private repository version does not match catalog repository_version")
            if repo.get("package_parity_status") != "MATCH" or not isinstance(repo.get("package_file_count"), int) or repo.get("package_file_count") < 1:
                fail(f"{key}: private source requires a positive package file count and exact package parity evidence")
            if repo.get("license_status") != "NOT_ASSESSED":
                fail(f"{key}: private source license status must remain explicit")
        if not plugin.get("primary_triggers") or not plugin.get("negative_triggers"):
            fail(f"{key}: positive and negative routing triggers are required")
        if not isinstance(plugin.get("instruction_skill_count"), int) or plugin["instruction_skill_count"] < 1:
            fail(f"{key}: instruction_skill_count must be a positive integer")
        current_skill_count = plugin.get("current_installed_skill_count")
        if current_skill_count is not None and (not isinstance(current_skill_count, int) or current_skill_count < plugin["instruction_skill_count"]):
            fail(f"{key}: current_installed_skill_count must be an integer >= snapshot-covered instruction_skill_count")
        snapshot_path = ROOT / plugin["instruction_snapshot_path"]
        if not snapshot_path.is_file():
            fail(f"{key}: instruction snapshot path is missing: {plugin['instruction_snapshot_path']}")
        if state == "pending_repository" and plugin.get("source_classification") != "NOT_IDENTIFIED":
            fail(f"{key}: pending repository must use NOT_IDENTIFIED classification")
        if state == "candidate_repository" and plugin.get("source_classification") != "CANDIDATE_INCOMPLETE":
            fail(f"{key}: candidate source must use CANDIDATE_INCOMPLETE classification")
        if state == "canonical_redirect" and plugin.get("source_classification") != "LEGACY_REDIRECT":
            fail(f"{key}: canonical redirect must use LEGACY_REDIRECT classification")
        if state == "private_repository_source" and plugin.get("source_classification") != "OFFICIAL_PRIVATE_REPOSITORY_LICENSE_UNASSESSED":
            fail(f"{key}: private repository source must disclose unassessed license/provenance status")
        if state == "integrated_submodule" and not plugin.get("source_classification", "").startswith("OFFICIAL_"):
            fail(f"{key}: integrated submodule must use an OFFICIAL source classification")
        for platform_field in ["platform_package_version", "platform_current_release_id", "platform_scope", "platform_discoverability", "platform_source_authority", "version_alignment_state", "repository_version", "version_alignment_note", "version_authority", "version_reconciliation_status", "source_sync_status"]:
            if platform_field not in plugin:
                fail(f"{key}: missing version-plane field '{platform_field}'")
        if not PLUGIN_CREATOR_RELEASE_ID_PATTERN.fullmatch(plugin["platform_current_release_id"]):
            fail(f"{key}: invalid Plugin Creator release ID")
        if plugin["platform_scope"] != "USER" or plugin["platform_discoverability"] != "PRIVATE":
            fail(f"{key}: Plugin Creator scope/discoverability metadata drift")
        alignment = plugin["version_alignment_state"]
        if alignment in {"SOURCE_AHEAD_OF_PLATFORM", "SOURCE_AND_PLATFORM_MATCH", "DEPLOYMENT_AHEAD_OF_SOURCE"} and not plugin.get("repository_version"):
            fail(f"{key}: source-backed version alignment requires repository_version")
        if alignment == "SOURCE_AND_PLATFORM_MATCH" and plugin["repository_version"] != plugin["platform_package_version"]:
            fail(f"{key}: SOURCE_AND_PLATFORM_MATCH versions do not match")
        if alignment == "SOURCE_AHEAD_OF_PLATFORM" and plugin["repository_version"] == plugin["platform_package_version"]:
            fail(f"{key}: SOURCE_AHEAD_OF_PLATFORM must contain differing versions")
        if alignment == "DEPLOYMENT_AHEAD_OF_SOURCE" and plugin["repository_version"] == plugin["platform_package_version"]:
            fail(f"{key}: DEPLOYMENT_AHEAD_OF_SOURCE must contain differing versions")
        parity = plugin.get("source_instruction_parity_status")
        if parity not in {"MATCH", "DRIFT_DETECTED", "NOT_COMPARED", "NOT_APPLICABLE"}:
            fail(f"{key}: invalid source_instruction_parity_status")
        if not plugin.get("source_instruction_parity_note"):
            fail(f"{key}: source_instruction_parity_note is required")
        if parity == "DRIFT_DETECTED" and plugin.get("source_sync_status") != "SOURCE_INSTRUCTION_DRIFT_DETECTED":
            fail(f"{key}: instruction drift must remain explicitly open")
        if parity == "MATCH" and plugin.get("source_sync_status") == "SOURCE_INSTRUCTION_DRIFT_DETECTED":
            fail(f"{key}: matching instruction state conflicts with drift status")
        if state == "private_repository_source":
            if parity != "MATCH" or plugin.get("source_sync_status") != "SOURCE_PACKAGE_PARITY_VERIFIED":
                fail(f"{key}: private source requires verified Plugin Creator/Git package parity")
            if plugin.get("instruction_source_authority") != "CANONICAL_REPOSITORY_SOURCE":
                fail(f"{key}: private source must designate the canonical repository as instruction authority")
        for related in plugin.get("related_plugins", []):
            if related not in plugin_key_set:
                fail(f"{key}: unknown related plugin '{related}'")

    submodules = parse_submodules(GITMODULES_PATH)
    for repo in repositories:
        path = repo.get("submodule_path")
        if repo.get("status") in {"integrated_submodule", "integrated_submodule_private"}:
            if not path:
                fail(f"{repo['repository_id']}: integrated repository has no submodule_path")
            entry = submodules.get(path)
            if not entry:
                fail(f"{repo['repository_id']}: {path} is not declared in .gitmodules")
            if entry["url"] != repo.get("url", "").removesuffix(".git") + ".git":
                fail(f"{repo['repository_id']}: .gitmodules URL does not match catalog URL")
            if not re.fullmatch(r"[0-9a-f]{40}", repo.get("pinned_commit", "")):
                fail(f"{repo['repository_id']}: pinned_commit must be a 40-character SHA")
    expected_submodule_count = sum(
        1 for repo in repositories
        if repo.get("status") in {"integrated_submodule", "integrated_submodule_private"}
    )
    if len(submodules) != expected_submodule_count:
        fail(
            f"Expected {expected_submodule_count} declared source submodules from the repository registry, "
            f"found {len(submodules)}"
        )

    snapshot_index = load_json(ROOT / "catalog" / "instruction-snapshots.json")
    if len(snapshot_index.get("plugins", [])) != len(plugins):
        fail("Instruction snapshot index must contain all registered plugin identities")
    if snapshot_index.get("total_skill_records") != sum(p["instruction_skill_count"] for p in plugins):
        fail("Instruction snapshot skill total does not match the plugin catalog")
    index_by_key = {p["plugin_key"]: p for p in snapshot_index["plugins"]}
    for plugin in plugins:
        indexed = index_by_key.get(plugin["plugin_key"])
        if not indexed:
            fail(f"{plugin['plugin_key']}: missing instruction snapshot index record")
        if indexed.get("skill_count") != plugin["instruction_skill_count"]:
            fail(f"{plugin['plugin_key']}: instruction snapshot skill count mismatch")
        if indexed.get("instruction_path") != plugin["instruction_snapshot_path"]:
            fail(f"{plugin['plugin_key']}: instruction snapshot path mismatch")
    print(f"PASS: {len(plugins)} unique plugin identities")
    print(f"PASS: {len(repositories)} repository records")
    print(f"PASS: {len(submodules)} declared and pinned source submodules")
    print("PASS: source-state, alias, relationship and repository URL consistency")
    print("PASS: every plugin has a segregated instruction snapshot/pointer and explicit routing boundaries")
    print(f"PASS: {snapshot_index['total_skill_records']} indexed skill instruction records across {len(plugins)} plugins")

    component_ids = [component.get("component_id") for component in engineering_components]
    if len(component_ids) != len(set(component_ids)):
        fail("Duplicate engineering component_id detected")
    for component in engineering_components:
        component_id = component.get("component_id", "<missing>")
        required_component_fields = [
            "display_name", "component_class", "repository_id", "version",
            "lifecycle_state", "acceptance_state", "runtime_state",
            "canonical_repository", "repository_visibility", "source_branch",
            "source_head_sha", "pull_request", "ci_evidence", "intended_systems",
            "implementation_capabilities", "authority_boundaries", "acceptance",
            "blockers", "prohibited_actions", "last_verified", "registration_state"
        ]
        for field in required_component_fields:
            if field not in component or component[field] in (None, ""):
                fail(f"{component_id}: engineering component is missing {field}")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", component_id):
            fail(f"{component_id}: invalid engineering component_id")
        repository = next((r for r in repositories if r.get("repository_id") == component["repository_id"]), None)
        if repository is None:
            fail(f"{component_id}: source repository is not registered")
        if repository.get("role") != "ecosystem_integration_component_source":
            fail(f"{component_id}: repository role must be ecosystem_integration_component_source")
        if repository.get("full_name", "").lower() != component["canonical_repository"].lower():
            fail(f"{component_id}: canonical repository does not match repository inventory")
        if repository.get("visibility") != component["repository_visibility"]:
            fail(f"{component_id}: repository visibility mismatch")
        if not re.fullmatch(r"[0-9a-f]{40}", component["source_head_sha"]):
            fail(f"{component_id}: source_head_sha must be a 40-character SHA")
        if component["lifecycle_state"] not in {"PROPOSED", "IMPLEMENTATION_BASELINE", "TECHNICAL_VERIFICATION", "HOST_ACCEPTANCE", "RELEASED", "DEPRECATED"}:
            fail(f"{component_id}: unsupported lifecycle_state")
        if component["acceptance_state"] not in {"NOT_STARTED", "PARTIAL", "PASS", "BLOCKED", "FAIL"}:
            fail(f"{component_id}: unsupported acceptance_state")
        if component["runtime_state"] not in {"NOT_CONNECTED", "CONNECTED_UNVERIFIED", "VERIFIED", "BLOCKED"}:
            fail(f"{component_id}: unsupported runtime_state")
        pull_request = component["pull_request"]
        if not isinstance(pull_request.get("number"), int) or not pull_request.get("url"):
            fail(f"{component_id}: pull_request must carry an integer number and URL")
        if pull_request.get("merged") and pull_request.get("draft"):
            fail(f"{component_id}: a merged PR cannot remain draft")
        ci_runs = component["ci_evidence"]
        if not isinstance(ci_runs, list) or not ci_runs:
            fail(f"{component_id}: at least one exact-head CI run is required")
        for run in ci_runs:
            if run.get("exact_head_sha") != component["source_head_sha"]:
                fail(f"{component_id}: CI evidence does not match exact source_head_sha")
            if run.get("conclusion") not in {"success", "failure", "cancelled", "neutral"}:
                fail(f"{component_id}: invalid CI conclusion")
            if not isinstance(run.get("run_id"), int) or not run.get("evidence_url"):
                fail(f"{component_id}: CI evidence requires run_id and evidence_url")
        acceptance_cases = component["acceptance"]
        expected_case_ids = [f"AC-{number:02d}" for number in range(1, 11)]
        if [case.get("id") for case in acceptance_cases] != expected_case_ids:
            fail(f"{component_id}: exactly AC-01 through AC-10 are required in order")
        allowed_case_states = {"PARTIAL", "PASS", "BLOCKED", "FAIL"}
        for case in acceptance_cases:
            if case.get("status") not in allowed_case_states or not case.get("evidence"):
                fail(f"{component_id}: every acceptance case requires a valid status and evidence")
        if component["runtime_state"] != "VERIFIED" and component["acceptance_state"] == "PASS":
            fail(f"{component_id}: acceptance cannot be PASS while runtime is not VERIFIED")
        if component["registration_state"] == "REGISTERED" and pull_request.get("draft"):
            fail(f"{component_id}: parent catalog registration cannot be REGISTERED while source PR remains draft")
    print(f"PASS: {len(engineering_components)} registered engineering components with exact-head evidence and explicit acceptance state")

    compatibility = load_json(ROOT / "catalog" / "compatibility-matrix.json")
    integration_edges = compatibility.get("integrations")
    if not isinstance(integration_edges, list) or len(integration_edges) != compatibility.get("integration_count"):
        fail("Compatibility matrix integration_count does not match entries")
    integration_ids = [edge.get("integration_id") for edge in integration_edges]
    if len(integration_ids) != len(set(integration_ids)):
        fail("Duplicate compatibility integration_id detected")
    for edge in integration_edges:
        for field in ["producer_plugin","consumer_plugin","canonical_truth_owner","purpose","input_artifacts","output_artifact","contract_version","handoff_type","status","schema_contract_test","contract_behavior_test","runtime_execution_test","host_activation_test"]:
            if field not in edge or edge[field] in (None, ""):
                fail(f"Compatibility edge {edge.get('integration_id')}: missing {field}")
        for owner_field in ["producer_plugin","consumer_plugin","canonical_truth_owner"]:
            if edge[owner_field] not in plugin_key_set:
                fail(f"Compatibility edge {edge['integration_id']}: unknown {owner_field}")
        allowed_status = {"INTERFACE_DEFINED_NOT_EXECUTED","CONTRACT_TESTED","HOST_ACTIVATION_TESTED","RUNTIME_VERIFIED","BLOCKED","DEPRECATED"}
        test_states = {"NOT_RUN","PASS","FAIL"}
        if edge["status"] not in allowed_status:
            fail(f"Compatibility edge {edge['integration_id']}: invalid status")
        for field in ["schema_contract_test","contract_behavior_test","host_activation_test","runtime_execution_test"]:
            if edge[field] not in test_states:
                fail(f"Compatibility edge {edge['integration_id']}: invalid {field} state")
        if edge["status"] == "CONTRACT_TESTED" and not (edge["schema_contract_test"] == "PASS" and edge["contract_behavior_test"] == "PASS"):
            fail(f"Compatibility edge {edge['integration_id']}: CONTRACT_TESTED requires C2 and C3 PASS")
        if edge["status"] == "CONTRACT_TESTED" and (edge["host_activation_test"] != "NOT_RUN" or edge["runtime_execution_test"] != "NOT_RUN"):
            fail(f"Compatibility edge {edge['integration_id']}: C4/C5 must remain independent from C2/C3")
    if len(integration_edges) != 15:
        fail("Expected 15 defined compatibility edges for the current matrix")
    print(f"PASS: {len(integration_edges)} cross-plugin compatibility edges with explicit ownership and test states")
    print("NOTE: static checks do not prove host activation or runtime execution")


if __name__ == "__main__":
    try:
        validate()
    except (ValueError, StopIteration) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
