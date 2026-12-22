"""Regression tests for ASC-G1 read-only registry reconciliation."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools import asc_g1_reconcile as g1


ROOT = Path(__file__).resolve().parents[1]


class AscG1ReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = g1.build_reconciliation()

    def test_current_candidate_baseline_preserves_historical_main_snapshot(self):
        self.assertEqual(
            g1.INPUTS["source_baseline_manifest"],
            "evidence/asc-g1/source-baseline-manifest-2026-12-22.json",
        )
        historical = json.loads(
            (ROOT / "evidence/asc-g1/source-baseline-manifest-2026-12-07.json").read_text(encoding="utf-8")
        )
        candidate = json.loads(
            (ROOT / "evidence/asc-g1/source-baseline-manifest-2026-12-22.json").read_text(encoding="utf-8")
        )
        self.assertEqual(historical["hso_ref"], "main")
        self.assertEqual(historical["hso_commit"], "bab0665e817487f68274cb6dc93b15be6bef9440")
        self.assertEqual(historical["snapshot_date"], "2026-12-07")
        self.assertEqual(candidate["hso_ref"], "feat/chscao-hsar-superhead-20261222")
        self.assertEqual(candidate["hso_commit"], "674bd8ea78b68881ab56133e6767b50af0f1c1c8")
        self.assertEqual(candidate["snapshot_date"], "2026-12-22")
        self.assertEqual(candidate["baseline_id"], "ASC-G1-SOURCE-BASELINE-2026-12-22-CHSCAO-CANDIDATE")
        self.assertEqual(
            {item["path"] for item in candidate["hso_files"]},
            set(["catalog/plugins.json","catalog/repositories.json","catalog/plugin-descriptor-registry.json","catalog/hso-runtime-capabilities.json","catalog/hso-routing-policy.json","governance/hso-execution-policy.json","docs/SOURCE-REPOSITORY-STATUS.md"]),
        )

    def test_full_snapshot_is_reconciled_without_claiming_gate_acceptance(self):
        self.assertEqual(self.report["gate"], "ASC-G1")
        self.assertEqual(self.report["mode"], "READ_ONLY_RECONCILIATION")
        self.assertEqual(self.report["disposition"], "RECONCILED_WITH_BLOCKERS")
        self.assertEqual(self.report["summary"]["hso_plugin_identities"], 32)
        self.assertEqual(self.report["summary"]["hsar_component_records"], 83)
        self.assertEqual(self.report["summary"]["gate_acceptance"], "BLOCKED_NOT_ACCEPTED")

    def test_every_catalog_identity_has_exactly_one_crosswalk_record(self):
        rows = self.report["plugin_reconciliation"]
        keys = [item["plugin_key"] for item in rows]
        self.assertEqual(len(keys), 31)
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(set(keys), {item["plugin_key"] for item in rows})

    def test_crosswalk_does_not_turn_spearhead_contract_roles_into_component_records(self):
        item = next(x for x in self.report["plugin_reconciliation"] if x["plugin_key"] == "skill-analyzer")
        self.assertEqual(item["hsar_mapping_status"], "SPECIALIST_CONTRACT_ROLE_ONLY")
        self.assertEqual(item["hsar_component_records"], [])

    def test_hsar_068_current_package_conflict_is_explicit(self):
        item = next(x for x in self.report["plugin_reconciliation"] if x["plugin_key"] == "hsar")
        self.assertEqual(item["catalog_release_version"], "0.6.8")
        self.assertEqual(item["version_assessment"]["status"], "VERSION_DRIFT")
        self.assertIn("0.6.7", item["version_assessment"]["distinct_values"])
        self.assertIn("0.6.8", item["version_assessment"]["distinct_values"])
        codes = {x["code"] for x in self.report["blockers"]}
        self.assertIn("HSAR_VERSION_METADATA_DRIFT", codes)

    def test_hsar_068_source_release_chain_remains_blocked(self):
        codes = {x["code"] for x in self.report["blockers"]}
        self.assertIn("HSAR_CANONICAL_SOURCE_NOT_ESTABLISHED", codes)
        self.assertIn("HSAR_PACKAGE_INVENTORY_NOT_RECONCILED", codes)
        lineage = self.report["hsar_component_summary"]["release_0_6_8_lineage"]
        self.assertEqual(lineage["reported_file_entry_count"], 173)
        self.assertEqual(lineage["exact_source_commit"], "BLOCKED_NOT_ESTABLISHED")

    def test_registry_row_46_is_not_runtime_invocation_evidence(self):
        lineage = self.report["hsar_component_summary"]["selected_component_records"]["hsar_source_lineage"]
        self.assertEqual(lineage["component_id"], 46)
        self.assertEqual(lineage["version"], "0.6.2")
        self.assertEqual(lineage["runtime_status"], "Not Run")
        self.assertIsNone(lineage["source_repository"])
        self.assertIsNone(lineage["source_commit_sha"])

    def test_hsar_component_registry_completeness_is_quantified(self):
        summary = self.report["hsar_component_summary"]
        self.assertEqual(summary["entity_type_counts"]["Sub-skill"], 58)
        self.assertEqual(summary["entity_type_counts"]["Skill"], 13)
        self.assertEqual(summary["entity_type_counts"]["Plugin"], 4)
        self.assertEqual(summary["record_count"], 83)

    def test_descriptor_snapshot_drift_is_not_silently_accepted(self):
        desc = self.report["descriptor_reconciliation"]
        self.assertEqual(desc["descriptor_registered_count"], 26)
        self.assertEqual(desc["descriptor_pending_count"], 2)
        self.assertEqual(desc["hso_catalog_count"], 31)
        self.assertEqual(desc["descriptor_baseline_registered_count"], 26)
        self.assertEqual(
            desc["catalog_keys_missing_from_descriptor"],
            ["creo-reconciliation-orchestrator", "external-security-research-orchestrator", "hook-creator-studio", "hsar-full-stack-comparative-intelligence"],
        )
        self.assertEqual(
            desc["descriptor_keys_missing_from_catalog"],
            ["hso-rea-defense-orchestrator"],
        )
        self.assertEqual(desc["plugin_creator_id_mismatches"], [])
        codes = {x["code"] for x in self.report["warnings"]}
        self.assertIn("PLUGIN_DESCRIPTOR_BASELINE_STALE", codes)

    def test_skill_analyzer_remote_mcp_capability_is_static_not_host_verified(self):
        cap = next(
            x for x in self.report["capability_reconciliation"]
            if x["capability_id"] == "plugin.skill.invoke.remote-mcp.skill-analyzer"
        )
        self.assertEqual(cap["registry_state"], "REGISTERED_STATIC_ONLY")
        self.assertEqual(cap["host_activation"], "NOT_VERIFIED")
        self.assertEqual(cap["invocation_status"], "NOT_RUN_OR_NOT_READ_BACK")

    def test_generic_plugin_invocation_is_not_registered(self):
        cap = next(
            x for x in self.report["capability_reconciliation"]
            if x["capability_id"] == "plugin.skill.invoke"
        )
        self.assertEqual(cap["registry_state"], "NOT_REGISTERED")

    def test_hsar_analytics_route_is_blocked_by_missing_exact_adapter(self):
        route = next(
            x for x in self.report["route_reconciliation"]
            if x["task_type"] == "plugin.data_analytics"
        )
        self.assertIn("plugin.skill.invoke.remote-mcp.hsar-data-analytics", route["missing_capabilities"])
        self.assertEqual(route["route_disposition"], "CAPABILITY_GAP")
        self.assertFalse(route["dispatch_authorized"])

    def test_private_fullstack_commit_readback_does_not_mutate_stale_catalog_state(self):
        item = next(
            x for x in self.report["plugin_reconciliation"]
            if x["plugin_key"] == "multifunctional-fullstack-developer-orchestrator"
        )
        self.assertEqual(item["catalog_source_state"], "pending_repository")
        self.assertEqual(
            item["source_lineage_state"],
            "PRIVATE_GITHUB_COMMIT_READBACK_NOT_REGISTERED_IN_HSO_REPOSITORY_INDEX",
        )
        self.assertEqual(
            item["private_repository_readback"]["exact_commit"],
            "28aae5b621bb7aa70965e5aff5f9efb1817ebeb0",
        )

    def test_evidence_snapshot_digests_are_present(self):
        self.assertGreaterEqual(len(self.report["input_digests"]), 10)
        self.assertTrue(all(len(value) == 64 for value in self.report["input_digests"].values()))
        self.assertGreaterEqual(len(self.report["source_baseline"]["baseline_files_verified"]), 7)

    def test_no_authority_host_or_capability_state_is_promoted(self):
        flags = self.report["promotion_invariants"]
        self.assertTrue(all(value is False for value in flags.values()))

    def test_duplicate_plugin_catalog_identity_is_rejected(self):
        data, _ = g1._load_inputs(ROOT)
        data["plugin_catalog"]["plugins"].append(copy.deepcopy(data["plugin_catalog"]["plugins"][0]))
        with self.assertRaisesRegex(g1.ReconciliationError, "duplicate plugin_key"):
            g1._validate_inputs(data)

    def test_crosswalk_must_cover_exactly_the_catalog_identity_set(self):
        data, _ = g1._load_inputs(ROOT)
        data["identity_crosswalk"]["mappings"].pop()
        with self.assertRaisesRegex(g1.ReconciliationError, "crosswalk must cover exactly"):
            g1._validate_inputs(data)

    def test_incomplete_hsar_pagination_is_rejected(self):
        data, _ = g1._load_inputs(ROOT)
        data["hsar_component_snapshot"]["source"]["has_more"] = True
        with self.assertRaisesRegex(g1.ReconciliationError, "pagination-complete"):
            g1._validate_inputs(data)

    def test_baseline_git_blob_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "source.txt").write_text("tampered", encoding="utf-8")
            manifest = {"hso_files": [{"path": "source.txt", "github_blob_sha": "0" * 40}]}
            with self.assertRaisesRegex(g1.ReconciliationError, "source baseline drift"):
                g1._validate_baseline_files(root, manifest)


if __name__ == "__main__":
    unittest.main()
