"""G1 Agent Registry Foundation contract and source-reconciliation tests."""
from __future__ import annotations

import copy
import json
import unittest

from jsonschema import Draft202012Validator, ValidationError

from tools.build_hso_agent_registry import OUTPUT, ROOT, build_registry
from tools.validate_hso_agent_registry import validate_registry_data


class HSOAgentRegistryFoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(OUTPUT.read_text(encoding="utf-8"))
        cls.schema = json.loads(
            (ROOT / "contracts" / "hso-agent-registry.schema.json").read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(cls.schema)
        cls.schema_validator = Draft202012Validator(cls.schema)

    def test_registry_matches_canonical_source_projection(self):
        summary = validate_registry_data(self.registry)
        self.assertEqual(summary["plugin_subjects"], self.registry["counts"]["plugin_subjects"])
        self.assertEqual(summary["execution_adapters"], self.registry["counts"]["execution_adapters"])
        self.assertEqual(summary["pending_descriptor_records"], self.registry["counts"]["pending_descriptor_records"])

    def test_all_hso_catalog_plugin_identities_are_present_once(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        subjects = [
            item for item in self.registry["subjects"]
            if item["subject_kind"] == "PLUGIN_SPECIALIST"
        ]
        expected = {item["plugin_key"] for item in catalog["plugins"]}
        observed = {item["identity_source"]["source_value"] for item in subjects}
        self.assertEqual(observed, expected)
        self.assertEqual(len(subjects), len(expected))

    def test_catalog_presence_does_not_establish_callability(self):
        for subject in self.registry["subjects"]:
            if subject["subject_kind"] != "PLUGIN_SPECIALIST":
                continue
            if not subject["capability_refs"]:
                self.assertEqual(subject["execution_profile"]["dispatch_eligibility"], "NOT_CONFIGURED")
            else:
                self.assertNotEqual(subject["execution_profile"]["qualification_status"], "QUALIFIED")

    def test_skill_analyzer_requires_runtime_probe(self):
        subject = next(item for item in self.registry["subjects"] if item["subject_id"] == "plugin:skill-analyzer")
        self.assertIn("plugin.skill.invoke.remote-mcp.skill-analyzer", subject["capability_refs"])
        self.assertEqual(subject["execution_profile"]["dispatch_eligibility"], "REQUIRES_RUNTIME_PROBE")
        self.assertEqual(subject["execution_profile"]["qualification_status"], "NOT_QUALIFIED")
        self.assertEqual(subject["execution_profile"]["qualification_evidence"], [])

    def test_descriptor_gaps_are_explicit(self):
        missing = [
            item for item in self.registry["subjects"]
            if item["subject_kind"] == "PLUGIN_SPECIALIST"
            and item["descriptor_binding"]["record_present"] is False
        ]
        self.assertTrue(missing)
        for subject in missing:
            self.assertEqual(subject["descriptor_binding"]["identity_match_status"], "NO_DESCRIPTOR_RECORD")
            self.assertEqual(subject["descriptor_binding"]["hsar_registration_status"], "NO_DESCRIPTOR_RECORD")

    def test_version_drift_is_preserved_not_resolved_by_last_write_wins(self):
        subjects = [
            item for item in self.registry["subjects"]
            if item["subject_kind"] == "PLUGIN_SPECIALIST"
        ]
        for subject in subjects:
            versions = {
                subject["version_reconciliation"][key]
                for key in (
                    "catalog_release_version",
                    "descriptor_plugin_creator_version",
                    "repository_package_version",
                )
                if subject["version_reconciliation"][key]
            }
            if len(versions) > 1:
                self.assertEqual(subject["version_reconciliation"]["status"], "DRIFT_DETECTED")

    def test_pending_descriptor_records_preserve_catalog_overlap_without_duplicate_subject(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        catalog_keys = {item["plugin_key"] for item in catalog["plugins"]}
        plugin_subject_keys = {
            item["identity_source"]["source_value"]
            for item in self.registry["subjects"]
            if item["subject_kind"] == "PLUGIN_SPECIALIST"
        }
        pending = self.registry["pending_descriptor_records"]
        self.assertEqual(len(pending), self.registry["source_baseline"]["descriptor_pending_count"])
        for item in pending:
            key = item["plugin_key"]
            if key in catalog_keys:
                self.assertEqual(item["plugin_catalog_overlap_status"], "MATCHES_CATALOG_IDENTITY")
                self.assertIn(key, plugin_subject_keys)
            else:
                self.assertEqual(item["plugin_catalog_overlap_status"], "NOT_IN_PLUGIN_CATALOG")
                self.assertNotIn(key, plugin_subject_keys)
            self.assertTrue(item["subject_id"].startswith("pending-descriptor:"))
        self.assertEqual(len({item["subject_id"] for item in pending}), len(pending))

    def test_adapter_capability_coverage_is_exact(self):
        source = json.loads((ROOT / "catalog" / "hso-runtime-capabilities.json").read_text(encoding="utf-8"))
        expected = {item["capability_id"] for item in source["capabilities"]}
        observed = {
            capability_id
            for subject in self.registry["subjects"]
            if subject["subject_kind"] == "EXECUTION_ADAPTER"
            for capability_id in subject["capability_refs"]
        }
        self.assertEqual(observed, expected)

    def test_test_only_adapter_cannot_become_general_execution(self):
        subject = next(
            item for item in self.registry["subjects"]
            if item["subject_id"] == "adapter:builtin.python.test-fault-injector"
        )
        self.assertEqual(subject["execution_profile"]["dispatch_eligibility"], "TEST_ONLY")
        self.assertEqual(subject["execution_profile"]["qualification_status"], "TEST_ONLY")

    def test_gov01_is_a_human_authority_not_an_invokable_agent(self):
        subject = next(item for item in self.registry["subjects"] if item["subject_id"] == "authority:GOV-01")
        self.assertEqual(subject["subject_kind"], "HUMAN_AUTHORITY")
        self.assertEqual(subject["capability_refs"], [])
        self.assertEqual(subject["execution_profile"]["dispatch_eligibility"], "NOT_APPLICABLE")
        self.assertEqual(subject["permission_profile"]["state"], "HUMAN_GOVERNANCE_AUTHORITY")

    def test_qualified_claim_requires_evidence(self):
        candidate = copy.deepcopy(self.registry)
        subject = next(item for item in candidate["subjects"] if item["subject_kind"] == "PLUGIN_SPECIALIST")
        subject["execution_profile"]["qualification_status"] = "QUALIFIED"
        subject["execution_profile"]["qualification_evidence"] = []
        with self.assertRaises(ValidationError):
            self.schema_validator.validate(candidate)

    def test_unknown_capability_reference_is_rejected(self):
        candidate = copy.deepcopy(self.registry)
        subject = next(item for item in candidate["subjects"] if item["subject_kind"] == "PLUGIN_SPECIALIST")
        subject["capability_refs"] = ["capability.not.registered"]
        with self.assertRaises(ValueError):
            validate_registry_data(candidate, compare_sources=False)

    def test_build_is_deterministic(self):
        self.assertEqual(self.registry, build_registry())



    def test_chscao_superhead_is_proposed_but_not_callable_or_permissioned(self):
        subject = next(item for item in self.registry["subjects"] if item["subject_id"] == "plugin:chscao-context-hypersensitive-capability-activation-orchestrator")
        self.assertEqual(subject["subject_kind"], "PLUGIN_SPECIALIST")
        self.assertTrue(subject["descriptor_binding"]["record_present"])
        self.assertEqual(subject["descriptor_binding"]["identity_match_status"], "MATCH")
        self.assertEqual(subject["descriptor_binding"]["proposed_superhead_id"], "hsar-chscao-capability-activation-superhead")
        self.assertEqual(subject["descriptor_binding"]["hsar_registration_status"], "PROPOSED_NOT_REGISTERED")
        self.assertEqual(subject["capability_refs"], [])
        self.assertEqual(subject["execution_profile"]["dispatch_eligibility"], "NOT_CONFIGURED")
        self.assertEqual(subject["permission_profile"]["state"], "DENY_BY_DEFAULT")

if __name__ == "__main__":
    unittest.main()
