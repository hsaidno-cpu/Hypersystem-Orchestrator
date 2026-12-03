from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_architecture_snapshot import DEFAULT_SOURCE_COMMIT, build_graph  # noqa: E402
from validate_architecture_graph import validate_graph_document  # noqa: E402


class ArchitectureSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.graph = build_graph(ROOT)
        cls.catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        fixture = ROOT / "apps/mission-control/src/lib/architecture/example-graph.json"
        cls.fixture = json.loads(fixture.read_text(encoding="utf-8"))

    def test_registry_snapshot_has_expected_identity_coverage(self) -> None:
        plugin_nodes = [node for node in self.graph["nodes"] if node["kind"] == "PLUGIN"]
        repository_nodes = [node for node in self.graph["nodes"] if node["kind"] == "REPOSITORY"]
        integration_nodes = [
            node for node in self.graph["nodes"]
            if node["id"].startswith("contract-int-")
        ]
        catalog_keys = {plugin["plugin_key"] for plugin in self.catalog["plugins"]}
        graph_plugin_keys = {node["id"] for node in plugin_nodes}
        self.assertEqual(len(plugin_nodes), self.catalog["expected_plugin_count"])
        self.assertEqual(graph_plugin_keys, catalog_keys)
        self.assertEqual(len(repository_nodes), 11)
        self.assertEqual(len(integration_nodes), 15)

    def test_registry_evidence_uses_a_commit_that_contains_the_registry_records(self) -> None:
        self.assertEqual(self.graph["snapshot"]["source_commit"], DEFAULT_SOURCE_COMMIT)
        esro_edge = next(
            edge for edge in self.graph["edges"]
            if edge["id"] == "contains-plugin-external-security-research-orchestrator"
        )
        self.assertIn(f"/blob/{DEFAULT_SOURCE_COMMIT}/catalog/plugins.json", esro_edge["evidence_ref"])

    def test_source_snapshot_never_claims_runtime_health(self) -> None:
        self.assertEqual(self.graph["snapshot"]["mode"], "SOURCE_SNAPSHOT")
        self.assertFalse(self.graph["snapshot"]["authoritative"])
        self.assertTrue(all(node["status"] == "UNKNOWN" for node in self.graph["nodes"]))

    def test_logo_analyzer_package_evidence_does_not_claim_canonical_source(self) -> None:
        logo = next(node for node in self.graph["nodes"] if node["id"] == "logo-analyzer")
        catalog_logo = next(item for item in self.catalog["plugins"] if item["plugin_key"] == "logo-analyzer")
        self.assertEqual(logo["status"], "UNKNOWN")
        self.assertEqual(logo["source"]["state"], "NOT_LINKED")
        self.assertIsNone(logo["attributes"]["source_repository_id"])
        self.assertEqual(logo["attributes"]["source_state"], "pending_repository")
        self.assertEqual(
            logo["source"]["ref"],
            f"https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/{DEFAULT_SOURCE_COMMIT}/catalog/plugins.json#plugin_key=logo-analyzer",
        )
        self.assertEqual(
            logo["evidence_ref"],
            f"https://chatgpt.com/plugins/{catalog_logo['plugin_creator_id']}",
        )
        self.assertEqual(
            logo["attributes"]["platform_current_release_id"],
            "pluginrel_6b110156330c81918301a916a6c0ed16",
        )
        self.assertEqual(logo["attributes"]["platform_package_version"], "0.1.1")
        self.assertEqual(logo["attributes"]["platform_scope"], "USER")
        self.assertEqual(logo["attributes"]["platform_discoverability"], "PRIVATE")

    def test_unknown_dependency_metadata_is_not_reported_as_zero(self) -> None:
        plugin = next(node for node in self.graph["nodes"] if node["id"] == "skill-analyzer")
        self.assertEqual(plugin["attributes"]["dependency_metadata_status"], "not_assessed")
        self.assertIsNone(plugin["attributes"]["hard_dependency_count"])

    def test_optional_handoff_is_not_promoted_to_hard_dependency(self) -> None:
        contract = next(
            node for node in self.graph["nodes"]
            if node["attributes"].get("dependency_classification") == "OPTIONAL"
        )
        self.assertEqual(contract["attributes"]["dependency_classification"], "OPTIONAL")
        self.assertTrue(contract["attributes"]["producer_plugin"])
        self.assertTrue(contract["attributes"]["consumer_plugin"])

    def test_all_relationships_have_provenance(self) -> None:
        self.assertTrue(self.graph["edges"])
        self.assertTrue(all(edge["evidence_status"] == "VERIFIED" for edge in self.graph["edges"]))
        self.assertTrue(all(edge["evidence_ref"] for edge in self.graph["edges"]))

    def test_generated_graph_passes_structural_validator(self) -> None:
        self.assertEqual(validate_graph_document(self.graph), [])

    def test_demo_fixture_cannot_claim_authority(self) -> None:
        graph = copy.deepcopy(self.fixture)
        graph["snapshot"]["authoritative"] = True
        self.assertTrue(any("non-authoritative" in item for item in validate_graph_document(graph)))

    def test_duplicate_node_identity_is_rejected(self) -> None:
        graph = copy.deepcopy(self.graph)
        graph["nodes"].append(copy.deepcopy(graph["nodes"][0]))
        self.assertTrue(any("duplicate node id" in item for item in validate_graph_document(graph)))

    def test_dangling_edge_is_rejected(self) -> None:
        graph = copy.deepcopy(self.graph)
        graph["edges"].append({
            "id": "dangling", "from": "hso", "to": "missing", "kind": "USES",
            "evidence_status": "UNKNOWN", "evidence_ref": None,
        })
        self.assertTrue(any("missing target" in item for item in validate_graph_document(graph)))

    def test_verified_node_requires_evidence(self) -> None:
        graph = copy.deepcopy(self.graph)
        graph["nodes"][0]["status"] = "VERIFIED"
        self.assertTrue(any("requires evidence_ref" in item for item in validate_graph_document(graph)))

    def test_parent_must_be_at_shallower_level(self) -> None:
        graph = copy.deepcopy(self.graph)
        target = next(node for node in graph["nodes"] if node["id"] == "skill-analyzer")
        target["level"] = 0
        self.assertTrue(any("shallower level" in item for item in validate_graph_document(graph)))


if __name__ == "__main__":
    unittest.main()
