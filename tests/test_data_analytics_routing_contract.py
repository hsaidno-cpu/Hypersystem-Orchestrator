"""HSO Data Analytics routing contract tests. No live HSAR invocation is expected here."""
from __future__ import annotations
import json
import tempfile
import unittest
from pathlib import Path
from tools import hso_super_orchestrator as hso

ROOT = Path(__file__).resolve().parents[1]
ROUTE_ACTION = "plugin.skill.invoke.remote-mcp.hsar-data-analytics"

class DataAnalyticsRoutingContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((ROOT / "catalog/plugins.json").read_text(encoding="utf-8"))
        cls.routes = json.loads((ROOT / "catalog/hso-routing-policy.json").read_text(encoding="utf-8"))
        cls.capabilities = json.loads((ROOT / "catalog/hso-runtime-capabilities.json").read_text(encoding="utf-8"))
        cls.handoff_schema = json.loads((ROOT / "contracts/data-analytics-handoff.schema.json").read_text(encoding="utf-8"))
        cls.integration = (ROOT / "architecture/HSAR-DATA-ANALYTICS-INTEGRATION.md").read_text(encoding="utf-8")
        cls.matrix = (ROOT / "architecture/RESPONSIBILITY-MATRIX.md").read_text(encoding="utf-8")

    def test_hsar_catalog_identity_and_expected_count(self):
        rows = self.catalog["plugins"]
        self.assertEqual(self.catalog["expected_plugin_count"], len(rows))
        self.assertIn("hyper-orchestrator", {x["plugin_key"] for x in rows})
        row = next(x for x in rows if x["plugin_key"] == "hsar")
        self.assertEqual(row["plugin_creator_id"], "plugins_6b07184f648081918f51a8495b59deac")
        self.assertEqual(row["platform_package_version"], "0.6.1")
        self.assertEqual(row["platform_current_release_id"], "pluginrel_6b0ad826766c8191aba0f770cade7f68")
        self.assertEqual(row["platform_scope"], "USER")
        self.assertEqual(row["platform_discoverability"], "PRIVATE")
        self.assertEqual(row["source_instruction_parity_status"], "NOT_COMPARED")

    def test_data_analytics_route_has_exactly_one_primary_owner(self):
        route = self.routes["task_types"]["plugin.data_analytics"]
        self.assertEqual(route["primary_owner"], "hsar")
        self.assertEqual(route["supporting_specialists"], [])
        self.assertEqual(route["action_id"], ROUTE_ACTION)
        self.assertEqual(route["required_capabilities"], [ROUTE_ACTION])

    def test_route_is_fail_closed_until_exact_host_capability_is_registered(self):
        route = hso.resolve_route("plugin.data_analytics", self.routes, self.catalog)
        self.assertEqual(route["primary_owner"], "hsar")
        registered = {x["capability_id"] for x in self.capabilities["capabilities"]}
        self.assertNotIn(ROUTE_ACTION, registered)
        capability_states = {x["capability_id"]: x["status"] for x in hso.discover_capabilities()["capabilities"]}
        self.assertNotIn(ROUTE_ACTION, capability_states)

    def test_unconfigured_route_cannot_create_an_execution_receipt(self):
        data = json.loads((ROOT / "examples/hso-runtime-execution.example.json").read_text(encoding="utf-8"))
        item = data["work_packages"][0]
        item["task_type"] = "plugin.data_analytics"
        item["action_id"] = ROUTE_ACTION
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            workspace = base / "workspace"
            result = hso.execute_workflow(
                data, workspace, base / "ledger.sqlite", base / "audit.jsonl", base / "receipt.json"
            )
            outcome = result["package_outcomes"][item["package_id"]]
            self.assertEqual(outcome["status"], "BLOCKED_CAPABILITY")
            self.assertFalse((workspace / item["target_path"]).exists())

    def test_roster_and_domain_boundaries_are_documented(self):
        text = self.integration + self.matrix
        for token in ["HSO core domain owners", "HSAR primary forensic spearheads", "PRE/RPEDS", "Anatomi Prompt v3.0", "SKILL ANALYZER", "A.S.F.R.E.E", "GrowthForge", "Agent Skills Atlas Data Analytics"]:
            self.assertIn(token.lower(), text.lower())

    def test_three_capability_levels_and_all_phase_gates_are_present(self):
        for token in ["CAPABILITY_SPECIFIED", "CAPABILITY_IMPLEMENTED_TESTED", "CAPABILITY_INDEPENDENTLY_VERIFIED_PRODUCTION", "P0", "P1", "P2", "P3", "P4"]:
            self.assertIn(token, self.integration)

    def test_handoff_schema_defines_primary_owner_and_data_scope(self):
        self.assertEqual(self.handoff_schema["properties"]["task_type"]["const"], "plugin.data_analytics")
        self.assertEqual(self.handoff_schema["properties"]["primary_owner"]["const"], "hsar")
        self.assertIn("data_scope", self.handoff_schema["required"])
        self.assertIn("privacy", self.handoff_schema["required"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
