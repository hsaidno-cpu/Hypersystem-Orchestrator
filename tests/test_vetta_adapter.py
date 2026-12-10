"""Regression tests for the HSO Vetta skills-only marketplace contract."""
import json
import unittest
from pathlib import Path

from tools.validate_vetta_adapter import ROOT, load_json, parse_frontmatter, validate


class VettaAdapterTests(unittest.TestCase):
    def test_marketplace_contract_validates(self):
        self.assertEqual(validate(), [])

    def test_only_three_skill_entries_are_registered(self):
        manifest = load_json(ROOT / ".vetta" / "marketplace.source.json")
        self.assertEqual(
            {item["slug"] for item in manifest["abilities"]},
            {
                "hso-ecosystem-audit",
                "hso-bounded-engineering",
                "hso-evidence-assurance",
            },
        )
        self.assertTrue(all(item["type"] == "skill" for item in manifest["abilities"]))

    def test_frontmatter_and_package_metadata_match(self):
        manifest = load_json(ROOT / ".vetta" / "marketplace.source.json")
        for ability in manifest["abilities"]:
            directory = ROOT / ability["source"]["path"]
            frontmatter = parse_frontmatter((directory / "SKILL.md").read_text(encoding="utf-8"))
            metadata = load_json(directory / "ability.json")
            self.assertEqual(frontmatter["name"], ability["slug"])
            self.assertEqual(frontmatter["description"], ability["description"])
            self.assertEqual(frontmatter["version"], ability["version"])
            self.assertEqual(metadata["slug"], ability["slug"])
            self.assertEqual(metadata["version"], ability["version"])

    def test_packages_have_no_mcp_or_plugin_runtime_manifest(self):
        manifest = load_json(ROOT / ".vetta" / "marketplace.source.json")
        for ability in manifest["abilities"]:
            directory = ROOT / ability["source"]["path"]
            files = {path.name for path in directory.iterdir() if path.is_file()}
            self.assertEqual(files, {"SKILL.md", "ability.json"})
            self.assertFalse((directory / "mcp.json").exists())
            self.assertFalse((directory / "plugin.json").exists())

    def test_activation_receipt_remains_not_run(self):
        receipt = load_json(ROOT / "integrations" / "vetta" / "host-activation-receipt.template.json")
        self.assertEqual(receipt["status"], "NOT_RUN")
        self.assertTrue(all(test["status"] == "NOT_RUN" for test in receipt["tests"]))


if __name__ == "__main__":
    unittest.main()
