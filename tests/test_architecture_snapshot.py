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
        fixture = ROOT / "apps/mission-control/src/lib/architecture/example-graph.json"
        cls.fixture = json.loads(fixture.read_text(encoding="utf-8"))

    def test_registry_snapshot_has_expected_identity_coverage(self) -> None:
        plugin_nodes = [node for node in self.graph["nodes"] if node["kind"] == "PLUGIN"]
        repository_nodes = [node for node in self.graph["nodes"] if node["kind"] == "REPOSITORY"]
        integration_nodes = [
            node for node in self.graph["nodes"]
            if node["id"].startswith("contract-int-")
        ]
        self.assertEqual(len(plugin_nodes), 28)
        self.assertEqual(len(repository_nodes), 12)
        self.assertEqual(len(integration_nodes), 15)
        component_nodes = [
            node for node in self.graph["nodes"]
            if node["attributes"].get("component_id")
        ]
        self.assertEqual(len(component_nodes), 2)

    def test_engineering_components_have_source_and_repository_lineage(self) -> None:
        component = next(
            node for node in self.graph["nodes"]
            if node["id"] == "component-hso-openclaw-bridge"
        )
        self.assertEqual(component["kind"], "COMPONENT")
        self.assertEqual(component["parent_id"], "engineering-component-portfolio")
        self.assertEqual(component["attributes"]["runtime_state"], "NOT_CONNECTED")
        self.assertEqual(
            component["attributes"]["source_head_sha"],
            "88a90cd2437b22cea5bc1fe70c1412902d9e6191",
        )
        self.assertIn(
            f"/blob/{DEFAULT_SOURCE_COMMIT}/catalog/engineering-components.json",
            component["source"]["ref"],
        )
        source_edge = next(
            edge for edge in self.graph["edges"]
            if edge["id"] == "maps-component-hso-openclaw-bridge-hso-openclaw-bridge"
        )
        self.assertEqual(source_edge["to"], "repo-hso-openclaw-bridge")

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
