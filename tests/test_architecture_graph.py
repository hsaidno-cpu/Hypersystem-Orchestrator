from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_architecture_graph import validate_graph_document  # noqa: E402


class ArchitectureGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        fixture = ROOT / "apps/mission-control/src/lib/architecture/example-graph.json"
        cls.graph = json.loads(fixture.read_text(encoding="utf-8"))

    def test_example_graph_is_valid(self) -> None:
        self.assertEqual(validate_graph_document(self.graph), [])

    def test_demo_fixture_cannot_claim_authority(self) -> None:
        graph = copy.deepcopy(self.graph)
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
        graph["snapshot"]["mode"] = "SOURCE_SNAPSHOT"
        graph["nodes"][0]["status"] = "VERIFIED"
        self.assertTrue(any("requires evidence_ref" in item for item in validate_graph_document(graph)))

    def test_parent_must_be_at_shallower_level(self) -> None:
        graph = copy.deepcopy(self.graph)
        graph["nodes"][2]["level"] = 0
        self.assertTrue(any("shallower level" in item for item in validate_graph_document(graph)))


if __name__ == "__main__":
    unittest.main()
