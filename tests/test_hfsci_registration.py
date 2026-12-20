"""Regression tests for the private HFSCI HSO registry integration."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_KEY = "hsar-full-stack-comparative-intelligence"
PLUGIN_ID = "plugins_6b273560d8648191bd476c24337b6ef0"
RELEASE_ID = "splugrel_6b273563220881919ea1df478d7f8335"


class HFSCIRegistrationTests(unittest.TestCase):
    def load(self, relative_path):
        return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))

    def test_catalog_identity_is_private_pointer_only(self):
        catalog = self.load("catalog/plugins.json")
        item = next(p for p in catalog["plugins"] if p["plugin_key"] == PLUGIN_KEY)
        self.assertEqual(catalog["expected_plugin_count"], len(catalog["plugins"]))
        self.assertEqual(item["plugin_creator_id"], PLUGIN_ID)
        self.assertEqual(item["platform_package_version"], "0.1.0")
        self.assertEqual(item["platform_current_release_id"], RELEASE_ID)
        self.assertEqual(item["platform_scope"], "USER")
        self.assertEqual(item["platform_discoverability"], "PRIVATE")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertIsNone(item["source_repository_id"])
        self.assertEqual(item["source_classification"], "NOT_IDENTIFIED")
        self.assertEqual(item["version_alignment_state"], "PLATFORM_ONLY_SOURCE_NOT_IDENTIFIED")
        self.assertEqual(item["source_instruction_parity_status"], "NOT_COMPARED")
        self.assertEqual(item["instruction_skill_count"], 1)
        self.assertIn("hsar", item["related_plugins"])
        self.assertIn("HMCQMA", item["purpose"])

    def test_distribution_is_snapshot_only_and_not_installable(self):
        registry = self.load("catalog/distribution-registry.json")
        item = next(p for p in registry["plugins"] if p["plugin_key"] == PLUGIN_KEY)
        self.assertEqual(registry["plugin_count"], len(registry["plugins"]))
        self.assertEqual(item["distribution_status"], "snapshot_only")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertEqual(item["license_status"], "not_assessed")
        self.assertIsNone(item["source_commit"])
        self.assertIsNone(item["package_artifact"])
        self.assertIn("CANONICAL_SOURCE_REPOSITORY_NOT_IDENTIFIED", item["blockers"])
        self.assertIn("PRIVATE_PLUGIN_CREATOR_USER_SCOPE_NOT_PUBLICLY_DISTRIBUTABLE", item["blockers"])
        self.assertIn("HOST_ADAPTER_NOT_CONFIGURED", item["blockers"])
        self.assertIn("HOST_SKILL_INDEXING_AND_INVOCATION_NOT_VERIFIED", item["blockers"])
        eligible = [
            p for p in registry["plugins"]
            if p["distribution_status"] in {"installable_public", "installable_private"}
        ]
        self.assertNotIn(item, eligible)

    def test_instruction_index_contains_metadata_only_descriptor(self):
        snapshots = self.load("catalog/instruction-snapshots.json")
        item = next(p for p in snapshots["plugins"] if p["plugin_key"] == PLUGIN_KEY)
        self.assertEqual(snapshots["total_skill_records"], sum(p["skill_count"] for p in snapshots["plugins"]))
        self.assertEqual(item["skill_count"], 1)
        self.assertEqual(item["plugin_creator_id"], PLUGIN_ID)
        self.assertEqual(item["plugin_creator_release_id"], RELEASE_ID)
        self.assertEqual(item["public_mirror_status"], "POINTER_AND_METADATA_ONLY")
        self.assertEqual(len(item["skills"]), 1)
        pointer_path = ROOT / item["instruction_path"]
        self.assertTrue(pointer_path.is_file())
        self.assertFalse((pointer_path.parent / "SKILL.md").exists())

    def test_architecture_projection_contains_unknown_plugin_node(self):
        graph = self.load("apps/mission-control/src/lib/architecture/source-graph.json")
        node = next(n for n in graph["nodes"] if n["id"] == PLUGIN_KEY)
        self.assertEqual(node["kind"], "PLUGIN")
        self.assertEqual(node["status"], "UNKNOWN")
        self.assertEqual(node["source"]["state"], "NOT_LINKED")
        self.assertEqual(node["attributes"]["distribution_status"], "snapshot_only")
        edge = next(e for e in graph["edges"] if e["id"] == "contains-plugin-" + PLUGIN_KEY)
        self.assertEqual(edge["from"], "plugin-portfolio")
        self.assertEqual(edge["to"], PLUGIN_KEY)
