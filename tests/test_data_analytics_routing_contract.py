"""HSO Data Analytics routing contract tests. No live HSAR invocation is expected here."""
from __future__ import annotations
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path
from tools import hso_super_orchestrator as hso

ROOT = Path(__file__).resolve().parents[1]
ROUTE_ACTION = "plugin.skill.invoke.remote-mcp.hsar-data-analytics"
MANIFEST_PATH = ROOT / "evidence" / "hsar" / "hsar-0.6.8-plugin-creator-inventory-manifest.json"
SOURCE_RECOVERY_PATH = ROOT / "evidence" / "hsar" / "hsar-source-identity-recovery-2026-12-03.json"


class DataAnalyticsRoutingContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((ROOT / "catalog/plugins.json").read_text(encoding="utf-8"))
        cls.routes = json.loads((ROOT / "catalog/hso-routing-policy.json").read_text(encoding="utf-8"))
        cls.capabilities = json.loads((ROOT / "catalog/hso-runtime-capabilities.json").read_text(encoding="utf-8"))
        cls.handoff_schema = json.loads((ROOT / "contracts/data-analytics-handoff.schema.json").read_text(encoding="utf-8"))
        cls.integration = (ROOT / "architecture/HSAR-DATA-ANALYTICS-INTEGRATION.md").read_text(encoding="utf-8")
        cls.matrix = (ROOT / "architecture/RESPONSIBILITY-MATRIX.md").read_text(encoding="utf-8")
        cls.descriptors = json.loads((ROOT / "catalog/plugin-descriptor-registry.json").read_text(encoding="utf-8"))
        cls.distribution = json.loads((ROOT / "catalog/distribution-registry.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.source_recovery = json.loads(SOURCE_RECOVERY_PATH.read_text(encoding="utf-8"))

    def test_hsar_catalog_identity_and_expected_count(self):
        rows = self.catalog["plugins"]
        self.assertEqual(self.catalog["expected_plugin_count"], len(rows))
        self.assertEqual(self.catalog["expected_plugin_count"], len(self.catalog["plugins"]))
        row = next(x for x in rows if x["plugin_key"] == "hsar")
        self.assertEqual(row["plugin_creator_id"], "plugins_6b07184f648081918f51a8495b59deac")
        self.assertEqual(row["platform_package_version"], "0.6.8")
        self.assertEqual(row["release_version"], "0.6.8")
        self.assertEqual(row["platform_current_release_id"], "pluginrel_6b10bdef60a481918a1444d79dfed51d")
        self.assertEqual(row["instruction_skill_count"], 40)
        self.assertEqual(row["instruction_capture_date"], "2026-11-28")
        self.assertIsNone(row["source_repository_id"])
        self.assertEqual(row["source_state"], "pending_repository")
        self.assertEqual(row["source_classification"], "NOT_IDENTIFIED")
        self.assertIsNone(row["repository_version"])
        self.assertEqual(row["version_alignment_state"], "PLATFORM_ONLY_SOURCE_NOT_IDENTIFIED")
        self.assertEqual(row["version_authority"], "PLUGIN_CREATOR_CURRENT_RELEASE_ONLY")
        self.assertEqual(row["version_reconciliation_status"], "NOT_VERIFIED")
        self.assertEqual(row["source_instruction_parity_status"], "NOT_COMPARED")
        self.assertEqual(row["source_sync_status"], "PRIVATE_PLUGIN_CREATOR_PACKAGE_ONLY_NO_CANONICAL_GITHUB_SOURCE")
        self.assertIn("a6597b05382e89ae3ecb53a135765e89ca165d2dac9856a944857aa7895ca0c1", row["source_instruction_parity_note"])

    def test_plugin_creator_inventory_manifest_is_complete_and_digest_bound(self):
        m = self.manifest
        self.assertEqual(m["schema_version"], "HSAR-PLUGIN-CREATOR-INVENTORY-MANIFEST/1.0.0")
        self.assertEqual(m["identity"]["plugin_id"], "plugins_6b07184f648081918f51a8495b59deac")
        self.assertEqual(m["identity"]["package_version"], "0.6.8")
        self.assertEqual(m["identity"]["release_id"], "pluginrel_6b10bdef60a481918a1444d79dfed51d")
        self.assertEqual(m["inventory"]["file_count"], 173)
        self.assertEqual(m["inventory"]["skill_instruction_file_count"], 54)
        self.assertEqual(len(m["inventory"]["files"]), 173)
        self.assertEqual(m["inventory"]["byte_count_matches"], 173)
        self.assertEqual(m["inventory"]["byte_count_mismatches"], 0)
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{64}", f["sha256"]) for f in m["inventory"]["files"]))
        canonical = "".join(
            f'{f["path"]}\t{f["size_bytes"]}\t{f["sha256"]}\n'
            for f in sorted(m["inventory"]["files"], key=lambda x: x["path"])
        )
        self.assertEqual(hashlib.sha256(canonical.encode("utf-8")).hexdigest(), "a6597b05382e89ae3ecb53a135765e89ca165d2dac9856a944857aa7895ca0c1")
        self.assertEqual(m["inventory"]["manifest_sha256"], "a6597b05382e89ae3ecb53a135765e89ca165d2dac9856a944857aa7895ca0c1")
        self.assertEqual(m["provenance"]["parity_verdict"], "NOT_COMPARABLE")
        self.assertIsNone(m["provenance"]["canonical_source_repository"])
        self.assertIsNone(m["provenance"]["exact_source_commit"])
        self.assertIsNone(m["provenance"]["archive_sha256"])

    def test_hso_snapshot_registries_are_synchronized_without_inventing_source(self):
        row = next(x for x in self.descriptors["registered_plugins"] if x["plugin_creator"]["id"] == "plugins_6b07184f648081918f51a8495b59deac")
        self.assertEqual(row["plugin_creator"]["version"], "0.6.8")
        self.assertEqual(row["file_inventory"]["observed_file_count"], 173)
        self.assertEqual(row["descriptor_state"]["package_inventory_manifest_sha256"], "a6597b05382e89ae3ecb53a135765e89ca165d2dac9856a944857aa7895ca0c1")
        self.assertEqual(row["source_state"], "pending_repository")
        self.assertIsNone(row["package_archive_sha256"])
        self.assertEqual(row["package_archive_checksum_status"], "PENDING_ARCHIVE_BYTES")
        dist = next(x for x in self.distribution["plugins"] if x["plugin_key"] == "hsar")
        self.assertEqual(dist["platform_package_version"], "0.6.8")
        self.assertEqual(dist["package_file_count"], 173)
        self.assertEqual(dist["package_inventory_manifest_sha256"], "a6597b05382e89ae3ecb53a135765e89ca165d2dac9856a944857aa7895ca0c1")
        self.assertEqual(dist["distribution_status"], "snapshot_only")
        self.assertIsNone(dist["source_commit"])
        self.assertIsNone(dist["package_artifact"])
        self.assertEqual(dist["license_status"], "not_assessed")
        self.assertIn("RELEASE_PRODUCING_SOURCE_COMMIT_NOT_IDENTIFIED", dist["blockers"])

    def test_source_identity_recovery_report_is_bounded_and_does_not_invent_a_source(self):
        report = self.source_recovery
        self.assertEqual(report["schema_version"], "HSAR-SOURCE-IDENTITY-RECOVERY-REPORT/1.0.0")
        self.assertEqual(report["target"]["package_version"], "0.6.8")
        self.assertEqual(report["target"]["release_id"], "pluginrel_6b10bdef60a481918a1444d79dfed51d")
        self.assertEqual(report["conclusion"]["canonical_source_repository"], "NOT_IDENTIFIED")
        self.assertEqual(report["conclusion"]["exact_release_producing_commit"], "NOT_IDENTIFIED")
        self.assertTrue(report["conclusion"]["no_claim_of_global_absence"])
        hsaidno = next(x for x in report["github_access_checks"]["installations"] if x["account"] == "hsaidno-cpu")
        self.assertEqual(hsaidno["repository_selection"], "all")
        self.assertEqual(hsaidno["accessible_repository_count"], 17)
        self.assertEqual(hsaidno["matching_hsar_repository_count"], 0)
        self.assertEqual(report["package_scan"]["files_read_for_pointer_scan"], 173)
        self.assertEqual(report["package_scan"]["files_containing_github_urls"], 0)
        self.assertEqual(report["package_scan"]["files_containing_40_hex_commit_candidates"], 1)
        self.assertEqual(report["constraints"]["remote_capability"], "BLOCKED_CAPABILITY")
        self.assertEqual(report["constraints"]["capability_activation"], "NOT_PERFORMED")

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

    def test_capability_levels_and_all_phase_gates_are_present(self):
        for token in ["CAPABILITY_SPECIFIED", "CAPABILITY_IMPLEMENTED_TESTED", "CAPABILITY_INDEPENDENTLY_VERIFIED_PRODUCTION", "P0", "P1", "P2", "P3", "P4", "NOT_COMPARABLE"]:
            self.assertIn(token, self.integration)


if __name__ == "__main__":
    unittest.main(verbosity=2)
