"""CREO HSO parent registration and non-promotion invariants."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_KEY = "creo-reconciliation-orchestrator"
PLUGIN_CREATOR_ID = "plugins_6b29e87eb8148191ab25827c7a1075b1"
RELEASE_ID = "splugrel_6b29e8818a9c819192d0a8bb271a3275"
EXPECTED_SKILLS = {
    "creo-orchestrator", "creo-source-reconciliation", "creo-contract-impact",
    "creo-9e-assurance", "creo-benchmark-verification", "creo-documentation-sync",
}


def load(relative_path):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


class CreoRegistrationTests(unittest.TestCase):
    def test_catalog_identity_is_private_metadata_only(self):
        catalog = load("catalog/plugins.json")
        entries = {item["plugin_key"]: item for item in catalog["plugins"]}
        item = entries[PLUGIN_KEY]
        self.assertEqual(catalog["expected_plugin_count"], len(catalog["plugins"]))
        self.assertEqual(len(catalog["plugins"]), 32)
        self.assertEqual(item["plugin_creator_id"], PLUGIN_CREATOR_ID)
        self.assertEqual(item["platform_package_version"], "0.1.0")
        self.assertEqual(item["platform_current_release_id"], RELEASE_ID)
        self.assertEqual(item["platform_scope"], "USER")
        self.assertEqual(item["platform_discoverability"], "PRIVATE")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertIsNone(item["source_repository_id"])
        self.assertEqual(item["source_classification"], "NOT_IDENTIFIED")
        self.assertEqual(item["instruction_skill_count"], 6)
        self.assertEqual(item["source_instruction_parity_status"], "NOT_COMPARED")

    def test_distribution_is_snapshot_only_and_blocked(self):
        registry = load("catalog/distribution-registry.json")
        entries = {item["plugin_key"]: item for item in registry["plugins"]}
        item = entries[PLUGIN_KEY]
        self.assertEqual(registry["plugin_count"], len(registry["plugins"]))
        self.assertEqual(len(registry["plugins"]), 32)
        self.assertEqual(item["distribution_status"], "snapshot_only")
        self.assertEqual(item["license_status"], "not_assessed")
        self.assertIsNone(item["package_artifact"])
        self.assertIn("PRIVATE_PLUGIN_CREATOR_USER_SCOPE_NOT_PUBLICLY_DISTRIBUTABLE", item["blockers"])
        self.assertIn("HSO_HOST_CAPABILITY_NOT_CONFIGURED", item["blockers"])
        self.assertIn("HOST_SKILL_INDEXING_AND_INVOCATION_NOT_VERIFIED", item["blockers"])

    def test_instruction_index_has_six_descriptors_without_private_bodies(self):
        index = load("catalog/instruction-snapshots.json")
        entries = {item["plugin_key"]: item for item in index["plugins"]}
        item = entries[PLUGIN_KEY]
        self.assertEqual(item["skill_count"], 6)
        self.assertEqual({skill["skill_name"] for skill in item["skills"]}, EXPECTED_SKILLS)
        self.assertEqual(item["plugin_creator_id"], PLUGIN_CREATOR_ID)
        self.assertEqual(item["plugin_creator_release_id"], RELEASE_ID)
        self.assertEqual(item["public_mirror_status"], "POINTER_AND_METADATA_ONLY")
        self.assertEqual(index["total_skill_records"], sum(plugin["skill_count"] for plugin in index["plugins"]))

    def test_private_pointer_and_integration_record_exist(self):
        pointer = (ROOT / "plugin-instructions/creo/PRIVATE-PACKAGE-REFERENCE.md").read_text(encoding="utf-8")
        integration = (ROOT / "docs/CREO-INTEGRATION.md").read_text(encoding="utf-8")
        self.assertIn(PLUGIN_CREATOR_ID, pointer)
        self.assertIn(RELEASE_ID, pointer)
        self.assertIn("does not mirror private instruction bodies", pointer.lower())
        self.assertNotIn("## CREO Master Orchestration Skill", pointer)
        self.assertIn("hso / hacp", integration.lower())
        self.assertIn("HSAR", integration)
        self.assertIn("SYSDEV", integration)
        self.assertIn("E9 Enduring", integration)
        self.assertIn("BLOCKED_CAPABILITY", integration)

    def test_hsar_mapping_is_only_against_the_historical_snapshot(self):
        crosswalk = load("catalog/asc-hsar-identity-crosswalk.json")
        entries = {item["plugin_key"]: item for item in crosswalk["mappings"]}
        item = entries[PLUGIN_KEY]
        self.assertEqual(item["mapping_status"], "NO_COMPONENT_RECORD_IN_SNAPSHOT")
        self.assertEqual(item["hsar_component_ids"], [])
        self.assertEqual(item["related_component_ids"], [])
        self.assertIn("2026-12-07", item["basis"])
        self.assertIn("NOT_ASSESSED", item["basis"])

    def test_hso_agent_registry_projects_creo_as_non_callable_identity(self):
        registry = load("catalog/hso-agent-registry.json")
        self.assertEqual(registry["counts"]["plugin_subjects"], 32)
        subject = next(item for item in registry["subjects"] if item["subject_id"] == "plugin:" + PLUGIN_KEY)
        self.assertEqual(subject["subject_kind"], "PLUGIN_SPECIALIST")
        self.assertEqual(subject["identity_status"], "REGISTERED_IN_CATALOG")
        self.assertIsNone(subject["source_binding"])
        self.assertEqual(subject["descriptor_binding"]["identity_match_status"], "NO_DESCRIPTOR_RECORD")
        self.assertEqual(subject["capability_refs"], [])
        self.assertEqual(subject["execution_profile"]["dispatch_eligibility"], "NOT_CONFIGURED")
        self.assertEqual(subject["execution_profile"]["qualification_status"], "NOT_CHECKED")
        self.assertEqual(subject["permission_profile"]["state"], "DENY_BY_DEFAULT")
        self.assertEqual(subject["health_state"], "NOT_PROBED")

    def test_no_descriptor_runtime_or_routing_promotion(self):
        for path in (
            "catalog/plugin-descriptor-registry.json",
            "catalog/hso-runtime-capabilities.json",
            "catalog/hso-routing-policy.json",
        ):
            self.assertNotIn(PLUGIN_KEY, json.dumps(load(path)))


if __name__ == "__main__":
    unittest.main()
