"""Validation tests for platform-level HSO engineering components."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EngineeringComponentRegistryTests(unittest.TestCase):
    def test_component_catalog_is_validated(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "validate_catalog.py")],
            cwd=ROOT, text=True, capture_output=True, check=False
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        components = json.loads((ROOT / "catalog" / "engineering-components.json").read_text(encoding="utf-8"))
        self.assertIn(f"PASS: {len(components['components'])} registered engineering components", result.stdout)

    def test_obsidian_bridge_is_not_misclassified_as_plugin(self):
        components = json.loads((ROOT / "catalog" / "engineering-components.json").read_text(encoding="utf-8"))
        plugins = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        repositories = json.loads((ROOT / "catalog" / "repositories.json").read_text(encoding="utf-8"))
        item = next(c for c in components["components"] if c["component_id"] == "hso-obsidian-knowledge-bridge")
        self.assertNotIn(item["component_id"], {p["plugin_key"] for p in plugins["plugins"]})
        repo = next(r for r in repositories["repositories"] if r["repository_id"] == item["repository_id"])
        self.assertEqual(repo["role"], "ecosystem_integration_component_source")
        self.assertEqual(repo["status"], "implementation_baseline_pending_acceptance")

    def test_exact_head_ci_does_not_promote_host_acceptance(self):
        components = json.loads((ROOT / "catalog" / "engineering-components.json").read_text(encoding="utf-8"))
        item = components["components"][0]
        self.assertEqual(item["acceptance_state"], "PARTIAL")
        self.assertEqual(item["runtime_state"], "NOT_CONNECTED")
        self.assertEqual(len(item["acceptance"]), 10)
        self.assertTrue(all(case["status"] == "PARTIAL" for case in item["acceptance"]))
        self.assertTrue(all(run["exact_head_sha"] == item["source_head_sha"] and run["conclusion"] == "success" for run in item["ci_evidence"]))

    def test_openqodex_remains_external_candidate_not_runtime_integrated(self):
        components = json.loads((ROOT / "catalog" / "engineering-components.json").read_text(encoding="utf-8"))
        repositories = json.loads((ROOT / "catalog" / "repositories.json").read_text(encoding="utf-8"))
        plugins = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        item = next(c for c in components["components"] if c["component_id"] == "openqodex-external-engineering-assurance-engine")
        source = next(r for r in repositories["repositories"] if r["repository_id"] == item["repository_id"])
        self.assertEqual(item["component_class"], "EXTERNAL_ENGINEERING_ASSURANCE_ENGINE")
        self.assertEqual(item["lifecycle_state"], "PROPOSED")
        self.assertEqual(item["acceptance_state"], "PARTIAL")
        self.assertEqual(item["runtime_state"], "NOT_CONNECTED")
        self.assertEqual(item["registration_state"], "REGISTERED")
        self.assertEqual(source["role"], "ecosystem_integration_component_source")
        self.assertEqual(source["status"], "candidate_not_integrated")
        self.assertNotIn("submodule_path", source)
        self.assertNotIn(item["component_id"], {p["plugin_key"] for p in plugins["plugins"]})
        self.assertFalse(any(case["status"] == "PASS" for case in item["acceptance"] if case["id"] in {"AC-06", "AC-07", "AC-08", "AC-09", "AC-10"}))

