"""Guard the Founder Skill source pin and GrowthForge ownership boundary."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FounderSkillSourcePinTests(unittest.TestCase):
    def test_source_record_matches_exact_upstream_pin(self):
        repos = json.loads((ROOT / "catalog" / "repositories.json").read_text(encoding="utf-8"))
        item = next(x for x in repos["repositories"] if x["repository_id"] == "founder-skill")
        self.assertEqual(item["full_name"], "Jakeschincariol/founder-skill")
        self.assertEqual(item["status"], "integrated_submodule")
        self.assertEqual(item["pinned_commit"], "fd9385b0cfe1b96bebce3898fbd506d73eff5a9d")
        self.assertEqual(item["submodule_path"], "plugins/founder-skill")
        self.assertEqual(item["license_status"], "MIT")

    def test_growthforge_remains_the_business_domain_owner(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        growthforge = next(x for x in catalog["plugins"] if x["plugin_key"] == "growthforge-business-os")
        self.assertEqual(growthforge["source_state"], "pending_repository")
        self.assertIsNone(growthforge["source_repository_id"])
        self.assertNotIn("founder-skill", {x["plugin_key"] for x in catalog["plugins"]})

    def test_source_adapter_is_not_active(self):
        contract = json.loads((ROOT / "integrations" / "founder-skill" / "adapter-contract.json").read_text(encoding="utf-8"))
        self.assertFalse(contract["activation"]["active"])
        self.assertEqual(contract["activation"]["host_indexing"], "NOT_CONFIGURED_FOR_FOUNDER_SKILL")
        self.assertEqual(contract["activation"]["live_invocation"], "NOT_RUN")


if __name__ == "__main__":
    unittest.main()
