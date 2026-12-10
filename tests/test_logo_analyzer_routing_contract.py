"""Fail-closed HSO route contract for the private Logo Analyzer package."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools import hso_super_orchestrator as hso

ROOT = Path(__file__).resolve().parents[1]
ACTION = "plugin.skill.invoke.logo-analyzer"


class LogoAnalyzerRoutingContractTests(unittest.TestCase):
    def test_route_has_one_primary_logo_domain_owner(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        routes = json.loads((ROOT / "catalog" / "hso-routing-policy.json").read_text(encoding="utf-8"))
        route = hso.resolve_route("plugin.logo_analysis", routes, catalog)

        self.assertEqual(route["primary_owner"], "logo-analyzer")
        self.assertEqual(route["supporting_specialists"], [])
        self.assertEqual(route["action_id"], ACTION)
        self.assertEqual(route["required_capabilities"], [ACTION])

    def test_exact_host_capability_is_absent_and_route_fails_closed(self):
        capabilities = json.loads((ROOT / "catalog" / "hso-runtime-capabilities.json").read_text(encoding="utf-8"))
        registered = {item["capability_id"] for item in capabilities["capabilities"]}
        self.assertNotIn(ACTION, registered)

        discovered = hso.discover_capabilities()
        discovered_ids = {item["capability_id"] for item in discovered["capabilities"]}
        self.assertNotIn(ACTION, discovered_ids)

    def test_execution_returns_blocked_capability_without_creating_target(self):
        data = json.loads((ROOT / "examples" / "hso-runtime-execution.example.json").read_text(encoding="utf-8"))
        item = data["work_packages"][0]
        item["task_type"] = "plugin.logo_analysis"
        item["action_id"] = ACTION
        item["target_path"] = "artifacts/logo-analysis-must-not-run.json"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"
            outcome = hso.execute_workflow(
                data,
                workspace,
                root / "ledger.sqlite",
                root / "audit.jsonl",
                root / "receipt.json",
            )["package_outcomes"][item["package_id"]]

            self.assertEqual(outcome["status"], "BLOCKED_CAPABILITY")
            self.assertIn(ACTION, outcome["missing_capabilities"])
            self.assertFalse((workspace / item["target_path"]).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
