#!/usr/bin/env python3
"""Build a deterministic, read-only HSO architecture snapshot from canonical registries."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OWNER_REPO = "hsaidno-cpu/Hypersystem-Orchestrator"
DEFAULT_SOURCE_COMMIT = "a44e2522bb7e1714dae21d511f0f912b62637744"

def read_json(root: Path, relative: str) -> dict[str, Any]:
    path = root / relative
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Cannot read {relative}: {error}") from error

def file_ref(path: str, source_commit: str, selector: str | None = None) -> str:
    url = f"https://github.com/{OWNER_REPO}/blob/{source_commit}/{path}"
    return f"{url}#{selector}" if selector else url

def repo_ref(repository: dict[str, Any]) -> tuple[str, str | None]:
    full_name = repository.get("full_name")
    if not isinstance(full_name, str) or not full_name.strip():
        return "NOT_LINKED", None
    pin = repository.get("pinned_commit")
    if isinstance(pin, str) and re.fullmatch(r"[0-9a-f]{40}", pin):
        return "VERIFIED_SOURCE", f"https://github.com/{full_name}/tree/{pin}"
    return "REFERENCE_ONLY", repository.get("url") or f"https://github.com/{full_name}"

def grid_position(center_x: float, center_z: float, index: int, columns: int, spacing: float, level: int, total_count: int) -> dict[str, float]:
    column = index % columns
    row = index // columns
    rows = math.ceil(total_count / columns)
    return {
        "x": center_x + (column - (columns - 1) / 2) * spacing,
        "y": 0.5 + level,
        "z": center_z + (row - (rows - 1) / 2) * spacing,
    }

def build_graph(root: Path = ROOT, source_commit: str = DEFAULT_SOURCE_COMMIT) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise ValueError("source_commit must be a full 40-character lowercase SHA")

    plugins_doc = read_json(root, "catalog/plugins.json")
    repositories_doc = read_json(root, "catalog/repositories.json")
    compatibility_doc = read_json(root, "catalog/compatibility-matrix.json")
    distribution_doc = read_json(root, "catalog/distribution-registry.json")
    engineering_components_doc = read_json(root, "catalog/engineering-components.json")

    plugins = plugins_doc.get("plugins", [])
    repositories = repositories_doc.get("repositories", [])
    integrations = compatibility_doc.get("integrations", [])
    distribution = distribution_doc.get("plugins", [])
    engineering_components = engineering_components_doc.get("components", [])

    plugin_by_key = {item.get("plugin_key"): item for item in plugins}
    repository_by_id = {item.get("repository_id"): item for item in repositories}
    distribution_by_key = {item.get("plugin_key"): item for item in distribution}
    if len(plugin_by_key) != len(plugins) or None in plugin_by_key:
        raise ValueError("Plugin registry has duplicate or missing plugin_key values")
    if len(repository_by_id) != len(repositories) or None in repository_by_id:
        raise ValueError("Repository registry has duplicate or missing repository_id values")
    if len(distribution_by_key) != len(distribution) or None in distribution_by_key:
        raise ValueError("Distribution registry has duplicate or missing plugin_key values")
    component_by_id = {item.get("component_id"): item for item in engineering_components}
    if len(component_by_id) != len(engineering_components) or None in component_by_id:
        raise ValueError("Engineering component registry has duplicate or missing component_id values")
    for component in engineering_components:
        if component.get("repository_id") not in repository_by_id:
            raise ValueError(f"Unknown engineering component repository: {component.get('component_id')}")
    if set(plugin_by_key) != set(distribution_by_key):
        raise ValueError("Plugin and distribution registries do not have matching identities")

    for integration in integrations:
        if integration.get("producer_plugin") not in plugin_by_key:
            raise ValueError(f"Unknown integration producer: {integration.get('integration_id')}")
        if integration.get("consumer_plugin") not in plugin_by_key:
            raise ValueError(f"Unknown integration consumer: {integration.get('integration_id')}")

    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    node_ids: set[str] = set()
    edge_ids: set[str] = set()

    def add_node(
        node_id: str, label: str, kind: str, level: int, parent_id: str | None,
        position: dict[str, float], summary: str, source_state: str,
        source_ref: str | None, attributes: dict[str, Any] | None = None,
    ) -> None:
        if node_id in node_ids:
            raise ValueError(f"Duplicate generated node id: {node_id}")
        node_ids.add(node_id)
        nodes.append({
            "id": node_id,
            "label": label,
            "kind": kind,
            "level": level,
            "parent_id": parent_id,
            "position": position,
            "status": "UNKNOWN",
            "summary": summary,
            "source": {"state": source_state, "ref": source_ref},
            "evidence_ref": None,
            "attributes": attributes or {},
        })

    def add_edge(edge_id: str, source_id: str, target_id: str, kind: str, evidence_ref: str) -> None:
        if edge_id in edge_ids:
            raise ValueError(f"Duplicate generated edge id: {edge_id}")
        edge_ids.add(edge_id)
        edges.append({
            "id": edge_id,
            "from": source_id,
            "to": target_id,
            "kind": kind,
            "evidence_status": "VERIFIED",
            "evidence_ref": evidence_ref,
        })

    add_node(
        "hso", "Hypersystem Orchestrator", "PLATFORM", 0, None,
        {"x": 0, "y": 0.5, "z": 0},
        "Canonical parent ecosystem repository. The snapshot describes registered architecture and declared relationships, not live runtime health.",
        "VERIFIED_SOURCE", file_ref("README.md", source_commit),
        {"repository": OWNER_REPO, "source_commit": source_commit, "authority": "parent ecosystem registry"},
    )

    containers = [
        ("plugin-portfolio", "Plugin Portfolio", "DOMAIN", -24, 0, "catalog/plugins.json"),
        ("source-repositories", "Source Repositories", "DATA", 24, 0, "catalog/repositories.json"),
        ("governance-contracts", "Catalog & Governance", "POLICY", 0, 22, "catalog/compatibility-matrix.json"),
        ("mission-control-observatory", "Mission Control & Observatory", "SERVICE", 0, -22, "docs/HSO-MISSION-CONTROL-ARCHITECTURE.md"),
        ("engineering-component-portfolio", "Engineering Components", "DOMAIN", 0, 44, "catalog/engineering-components.json"),
    ]
    for node_id, label, kind, x, z, source_path in containers:
        add_node(
            node_id, label, kind, 1, "hso",
            {"x": x, "y": 1.5, "z": z},
            "Navigational container. Child blocks are loaded progressively by semantic level.",
            "VERIFIED_SOURCE", file_ref(source_path, source_commit),
            {"container": True},
        )
        add_edge(f"contains-hso-{node_id}", "hso", node_id, "CONTAINS", file_ref(source_path, source_commit))

    # Plugin identities are the authoritative portfolio records; runtime state is deliberately UNKNOWN.
    for index, plugin in enumerate(plugins):
        key = plugin["plugin_key"]
        repo_id = plugin.get("source_repository_id")
        repository = repository_by_id.get(repo_id)
        dist = distribution_by_key[key]
        state, reference = repo_ref(repository) if repository else ("NOT_LINKED", None)
        source_ref = reference or file_ref("catalog/plugins.json", source_commit, f"plugin_key={key}")
        if repository is None:
            state = "NOT_LINKED"
        hard_dependencies = dist.get("hard_dependencies")
        dependency_status = dist.get("dependency_metadata_status", "not_assessed")
        dependency_count = len(hard_dependencies) if dependency_status == "assessed" and isinstance(hard_dependencies, list) else None
        attributes = {
            "primary_domain": plugin.get("primary_domain"),
            "responsibility_owner": plugin.get("responsibility_owner"),
            "source_repository_id": repo_id,
            "source_state": plugin.get("source_state"),
            "release_version": plugin.get("release_version"),
            "source_classification": plugin.get("source_classification"),
            "distribution_status": dist.get("distribution_status"),
            "source_version": dist.get("source_version"),
            "platform_package_version": dist.get("platform_package_version"),
            "dependency_metadata_status": dependency_status,
            "hard_dependency_count": dependency_count,
        }
        add_node(
            key, plugin.get("display_name") or key, "PLUGIN", 2, "plugin-portfolio",
            grid_position(-24, 0, index, 6, 6, 2, len(plugins)),
            (plugin.get("purpose") or "Plugin identity from the parent registry.")[:320],
            state, source_ref, attributes,
        )
        add_edge(
            f"contains-plugin-{key}", "plugin-portfolio", key, "CONTAINS",
            file_ref("catalog/plugins.json", source_commit, f"plugin_key={key}"),
        )

    # The parent registry is the only source of repository identity and pins.
    external_repositories = [
        item for item in repositories
        if item.get("role") != "central_ecosystem_repository"
    ]
    for index, repository in enumerate(external_repositories):
        repository_id = repository["repository_id"]
        state, reference = repo_ref(repository)
        attributes = {
            "full_name": repository.get("full_name"),
            "role": repository.get("role"),
            "visibility": repository.get("visibility"),
            "registry_status": repository.get("status"),
            "default_branch": repository.get("default_branch"),
            "pinned_commit": repository.get("pinned_commit"),
            "submodule_path": repository.get("submodule_path"),
            "license_status": repository.get("license_status"),
        }
        add_node(
            f"repo-{repository_id}", repository.get("full_name") or repository_id,
            "REPOSITORY", 2, "source-repositories",
            grid_position(24, 0, index, 4, 7, 2, len(external_repositories)),
            repository.get("notes", "Repository identity from the parent source inventory.")[:300],
            state, reference, attributes,
        )
        add_edge(
            f"contains-repo-{repository_id}", "source-repositories", f"repo-{repository_id}",
            "CONTAINS", file_ref("catalog/repositories.json", source_commit, f"repository_id={repository_id}"),
        )

    # Engineering components are independent implementation units, not plugin identities.
    for index, component in enumerate(engineering_components):
        component_id = component["component_id"]
        repository_id = component["repository_id"]
        repository = repository_by_id[repository_id]
        component_node_id = f"component-{component_id}"
        ci_evidence = component.get("ci_evidence", [])
        latest_ci = ci_evidence[-1] if ci_evidence else {}
        pull_request = component.get("pull_request", {})
        capabilities = component.get("implementation_capabilities", [])
        attributes = {
            "component_id": component_id,
            "component_class": component.get("component_class"),
            "version": component.get("version"),
            "lifecycle_state": component.get("lifecycle_state"),
            "acceptance_state": component.get("acceptance_state"),
            "runtime_state": component.get("runtime_state"),
            "repository_id": repository_id,
            "repository_visibility": component.get("repository_visibility"),
            "source_branch": component.get("source_branch"),
            "source_head_sha": component.get("source_head_sha"),
            "child_pr_number": pull_request.get("number"),
            "child_pr_draft": pull_request.get("draft"),
            "ci_run_id": latest_ci.get("run_id"),
            "ci_conclusion": latest_ci.get("conclusion"),
            "registration_state": component.get("registration_state"),
        }
        add_node(
            component_node_id, component.get("display_name") or component_id,
            "COMPONENT", 2, "engineering-component-portfolio",
            grid_position(0, 44, index, 3, 7, 2, len(engineering_components)),
            ("; ".join(capabilities) or "Engineering component from the HSO registry.")[:320],
            "VERIFIED_SOURCE",
            file_ref("catalog/engineering-components.json", source_commit, f"component_id={component_id}"),
            attributes,
        )
        add_edge(
            f"contains-{component_node_id}", "engineering-component-portfolio",
            component_node_id, "CONTAINS",
            file_ref("catalog/engineering-components.json", source_commit, f"component_id={component_id}"),
        )
        add_edge(
            f"maps-{component_node_id}-{repository_id}", component_node_id,
            f"repo-{repository_id}", "RELATED_TO",
            file_ref("catalog/engineering-components.json", source_commit, f"component_id={component_id}")
            + " | " + file_ref("catalog/repositories.json", source_commit, f"repository_id={repository_id}"),
        )

    # Connect a plugin identity to its declared source repository. This is a registry mapping, not runtime use.
    for plugin in plugins:
        repository_id = plugin.get("source_repository_id")
        repository = repository_by_id.get(repository_id)
        if repository and repository.get("role") != "central_ecosystem_repository":
            add_edge(
                f"maps-{plugin['plugin_key']}-{repository_id}", plugin["plugin_key"],
                f"repo-{repository_id}", "RELATED_TO",
                file_ref("catalog/plugins.json", source_commit, f"plugin_key={plugin['plugin_key']}")
                + " | " + file_ref("catalog/repositories.json", source_commit, f"repository_id={repository_id}"),
            )

    governance_components = [
        ("plugin-catalog", "Plugin Identity Catalog", "DATA", "Machine-readable identity, responsibility and source-state records.", "catalog/plugins.json"),
        ("repository-registry", "Repository Registry", "DATA", "Canonical repository identities, roles, pins and source inventory.", "catalog/repositories.json"),
        ("compatibility-matrix", "Compatibility Matrix", "CONTRACT", "Declared producer-to-consumer integration contracts. A contract is not proof of live invocation.", "catalog/compatibility-matrix.json"),
        ("distribution-registry", "Distribution Registry", "DATA", "Installability, package, rights and dependency-readiness metadata.", "catalog/distribution-registry.json"),
        ("responsibility-matrix", "Responsibility Matrix", "POLICY", "Domain accountability and one-owner-per-concern boundaries.", "architecture/RESPONSIBILITY-MATRIX.md"),
        ("plugin-positioning", "Plugin Positioning", "POLICY", "Primary trigger, negative trigger and non-duplication boundaries.", "architecture/PLUGIN-POSITIONING.md"),
    ]
    governance_ids: set[str] = set()
    for index, (node_id, label, kind, summary, source_path) in enumerate(governance_components):
        governance_ids.add(node_id)
        add_node(
            node_id, label, kind, 2, "governance-contracts",
            grid_position(0, 22, index, 3, 6, 2, len(governance_components)),
            summary, "VERIFIED_SOURCE", file_ref(source_path, source_commit),
            {"source_path": source_path},
        )
        add_edge(
            f"contains-{node_id}", "governance-contracts", node_id, "CONTAINS",
            file_ref(source_path, source_commit),
        )

    operational_components = [
        ("mission-control-app", "Mission Control App", "SERVICE", "Authenticated Next.js operational read model. Its credentials and live synchronization remain separate acceptance gates.", "apps/mission-control/README.md", "VERIFIED_SOURCE"),
        ("supabase-read-model", "Supabase Read Model", "DATA", "Normalized operational snapshots and event inbox; never overrides authoritative source systems.", "docs/HSO-MISSION-CONTROL-ARCHITECTURE.md", "VERIFIED_SOURCE"),
        ("observatory-workspace", "Architecture Workspace", "COMPONENT", "Local architecture composition workspace on the draft feature branch.", "apps/mission-control/src/app/architecture/architecture-workspace.tsx", "LOCAL_DRAFT"),
        ("rendering-core", "Lightweight 3D Renderer", "COMPONENT", "Instanced semantic blocks, demand rendering, capped DPR and progressive LOD.", "apps/mission-control/src/app/architecture/architecture-scene.tsx", "LOCAL_DRAFT"),
        ("architecture-graph-contract", "Architecture Graph Contract", "CONTRACT", "Versioned graph shape with source and evidence invariants.", "contracts/architecture-graph.schema.json", "LOCAL_DRAFT"),
        ("architecture-graph-validator", "Graph Validator", "COMPONENT", "Fail-closed structural and evidence validation for architecture snapshots.", "tools/validate_architecture_graph.py", "LOCAL_DRAFT"),
        ("lego-interaction-model", "Digital Brick Interaction", "COMPONENT", "Local-only block creation, hierarchy, snap movement, draft relationships and JSON export.", "apps/mission-control/src/app/architecture/architecture-workspace.tsx", "LOCAL_DRAFT"),
    ]
    for index, (node_id, label, kind, summary, source_path, source_state) in enumerate(operational_components):
        ref_commit = source_commit if source_state == "VERIFIED_SOURCE" else "527d710a9081028698798e8bf5c8625e4ca74eb9"
        add_node(
            node_id, label, kind, 2, "mission-control-observatory",
            grid_position(0, -22, index, 3, 6, 2, len(operational_components)),
            summary, source_state, file_ref(source_path, ref_commit),
            {"source_path": source_path, "implementation_state": "FOUNDATION_PREVIEW" if source_state == "LOCAL_DRAFT" else "REGISTERED"},
        )
        add_edge(
            f"contains-{node_id}", "mission-control-observatory", node_id, "CONTAINS",
            file_ref(source_path, ref_commit),
        )

    # Each handoff becomes a selectable connector block. Runtime state remains UNKNOWN.
    for index, integration in enumerate(integrations):
        integration_id = integration["integration_id"]
        producer = integration["producer_plugin"]
        consumer = integration["consumer_plugin"]
        attributes = {
            "producer_plugin": producer,
            "consumer_plugin": consumer,
            "handoff_type": integration.get("handoff_type"),
            "dependency_classification": integration.get("dependency"),
            "contract_version": integration.get("contract_version"),
            "declared_contract_status": integration.get("status"),
            "schema_contract_test": integration.get("schema_contract_test"),
            "contract_behavior_test": integration.get("contract_behavior_test"),
            "host_activation_test": integration.get("host_activation_test"),
            "runtime_execution_test": integration.get("runtime_execution_test"),
        }
        add_node(
            f"contract-{integration_id.lower()}", integration_id, "CONTRACT", 3,
            "compatibility-matrix", grid_position(0, 29, index, 4, 5, 3, len(integrations)),
            integration.get("purpose", "Declared integration handoff; runtime invocation is not implied.")[:300],
            "VERIFIED_SOURCE",
            file_ref("catalog/compatibility-matrix.json", source_commit, f"integration_id={integration_id}"),
            attributes,
        )
        ref = file_ref("catalog/compatibility-matrix.json", source_commit, f"integration_id={integration_id}")
        add_edge(f"handoff-source-{integration_id}", producer, f"contract-{integration_id.lower()}", "ROUTES_TO", ref)
        add_edge(f"handoff-target-{integration_id}", f"contract-{integration_id.lower()}", consumer, "ROUTES_TO", ref)

    graph = {
        "schema_version": "1.0.0",
        "graph_id": "hso-360-source-snapshot",
        "snapshot": {
            "mode": "SOURCE_SNAPSHOT",
            "authoritative": False,
            "captured_at": None,
            "source_commit": source_commit,
            "note": "Read-only projection of HSO parent registries at the recorded source commit. Node runtime status remains UNKNOWN. Registry mappings and contract-test declarations do not prove host activation, live invocation, package parity, external repository freshness or production health.",
        },
        "nodes": nodes,
        "edges": edges,
    }
    return graph

def first_difference(expected: Any, actual: Any, path: str = "$") -> tuple[str, Any, Any] | None:
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(set(expected) | set(actual)):
            if key not in expected:
                return f"{path}.{key}", "<missing>", actual[key]
            if key not in actual:
                return f"{path}.{key}", expected[key], "<missing>"
            difference = first_difference(expected[key], actual[key], f"{path}.{key}")
            if difference:
                return difference
        return None
    if isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            return f"{path}.length", len(expected), len(actual)
        for index, (left, right) in enumerate(zip(expected, actual)):
            difference = first_difference(left, right, f"{path}[{index}]")
            if difference:
                return difference
        return None
    if expected != actual:
        return path, expected, actual
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-commit", default=DEFAULT_SOURCE_COMMIT)
    parser.add_argument("--output", default=str(ROOT / "apps/mission-control/src/lib/architecture/source-graph.json"))
    parser.add_argument("--check", action="store_true", help="Fail if the committed generated snapshot differs from the current registries.")
    args = parser.parse_args()
    try:
        graph = build_graph(ROOT, args.source_commit)
        rendered = json.dumps(graph, ensure_ascii=False, indent=2) + "\n"
        output = Path(args.output)
        if args.check:
            current = json.loads(output.read_text(encoding="utf-8"))
            if current != graph:
                difference = first_difference(graph, current)
                if difference:
                    path, expected, actual = difference
                    print(f"DIFF: {path}")
                    print(f"EXPECTED: {str(expected)[:300]}")
                    print(f"ACTUAL: {str(actual)[:300]}")
                print(f"FAIL: generated snapshot is stale: {output}")
                return 1
            print(f"PASS: source snapshot matches registries ({len(graph['nodes'])} nodes, {len(graph['edges'])} edges)")
            return 0
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
        print(f"BUILT: {output} ({len(graph['nodes'])} nodes, {len(graph['edges'])} edges)")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}")
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
