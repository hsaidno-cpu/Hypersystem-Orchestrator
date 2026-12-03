"""HSO contract for the private Fullstack / IT / AI engineering superhead."""
from __future__ import annotations
import json
import tempfile
import unittest
from pathlib import Path
from tools import hso_super_orchestrator as hso

ROOT = Path(__file__).resolve().parents[1]
TASK_TYPE = "plugin.fullstack_it_ai_engineering"
ACTION_ID = "plugin.skill.invoke.fullstack-it-ai-engineering"
PLUGIN_KEY = "multifunctional-fullstack-developer-orchestrator"


class FullstackEngineeringRoutingContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((ROOT / "catalog/plugins.json").read_text(encoding="utf-8"))
        cls.snapshots = json.loads((ROOT / "catalog/instruction-snapshots.json").read_text(encoding="utf-8"))
        cls.routes = json.loads((ROOT / "catalog/hso-routing-policy.json").read_text(encoding="utf-8"))
        cls.capabilities = json.loads((ROOT / "catalog/hso-runtime-capabilities.json").read_text(encoding="utf-8"))
        cls.distribution = json.loads((ROOT / "catalog/distribution-registry.json").read_text(encoding="utf-8"))

    def test_private_package_pointer_and_skill_count(self):
        row = next(x for x in self.catalog["plugins"] if x["plugin_key"] == PLUGIN_KEY)
        index = next(x for x in self.snapshots["plugins"] if x["plugin_key"] == PLUGIN_KEY)
        self.assertEqual(self.catalog["expected_plugin_count"], len(self.catalog["plugins"]))
        self.assertEqual(row["plugin_creator_id"], "plugins_6b0d6890c7648191a6e5c6dd3ea03c3c")
        self.assertEqual(row["platform_package_version"], "0.1.0")
        self.assertEqual(row["platform_current_release_id"], "pluginrel_6b0d6893f6708191aba0f770cade7f68")
        self.assertEqual(row["platform_scope"], "USER")
        self.assertEqual(row["platform_discoverability"], "PRIVATE")
        self.assertEqual(row["source_state"], "pending_repository")
        self.assertIsNone(row["source_repository_id"])
        self.assertEqual(row["source_classification"], "NOT_IDENTIFIED")
        self.assertEqual(row["instruction_skill_count"], 19)
        self.assertEqual(index["skill_count"], 19)
        self.assertEqual(index["plugin_creator_release_id"], "pluginrel_6b0d6893f6708191aba0f770cade7f68")
        self.assertEqual(index["public_mirror_status"], "POINTER_AND_METADATA_ONLY")
        pointer = ROOT / row["instruction_snapshot_path"]
        self.assertTrue(pointer.is_file())
        self.assertIn("private instruction bodies", pointer.read_text(encoding="utf-8").lower())

    def test_distribution_stays_snapshot_only_and_non_installable(self):
        record = next(x for x in self.distribution["plugins"] if x["plugin_key"] == PLUGIN_KEY)
        self.assertEqual(self.distribution["plugin_count"], len(self.distribution["plugins"]))
        self.assertEqual(self.distribution["plugin_count"], self.catalog["expected_plugin_count"])
        self.assertEqual(record["distribution_status"], "snapshot_only")
        self.assertEqual(record["source_state"], "pending_repository")
        self.assertIsNone(record["package_artifact"])
        self.assertIn("PRIVATE_PLUGIN_CREATOR_SCOPE_NOT_PUBLICLY_INSTALLABLE", record["blockers"])
        self.assertIn("HSO_HOST_CAPABILITY_NOT_CONFIGURED", record["blockers"])

    def test_route_has_one_primary_owner(self):
        route = self.routes["task_types"][TASK_TYPE]
        self.assertEqual(route["primary_owner"], PLUGIN_KEY)
        self.assertEqual(route["supporting_specialists"], [])
        self.assertEqual(route["action_id"], ACTION_ID)
        self.assertEqual(route["required_capabilities"], [ACTION_ID])

    def test_missing_exact_host_capability_stays_unregistered(self):
        registered = {x["capability_id"] for x in self.capabilities["capabilities"]}
        self.assertNotIn(ACTION_ID, registered)

    def test_unconfigured_route_blocks_before_target_write(self):
        data = json.loads((ROOT / "examples/hso-runtime-execution.example.json").read_text(encoding="utf-8"))
        item = data["work_packages"][0]
        item["task_type"] = TASK_TYPE
        item["action_id"] = ACTION_ID
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            workspace = base / "workspace"
            result = hso.execute_workflow(data, workspace, base / "ledger.sqlite", base / "audit.jsonl", base / "receipt.json")
            outcome = result["package_outcomes"][item["package_id"]]
            self.assertEqual(outcome["status"], "BLOCKED_CAPABILITY")
            self.assertFalse((workspace / item["target_path"]).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
