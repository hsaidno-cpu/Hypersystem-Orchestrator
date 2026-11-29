"""Schema validation for HSAR-HBB dependency and acceptance contracts."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "contracts" / "hsar-hbb"


class HsarHbbManifestAndSuiteSchemaTests(unittest.TestCase):
    def test_dependency_manifest_schema_and_example(self):
        schema = json.loads((PACKAGE / "dependency-manifest.schema.json").read_text(encoding="utf-8"))
        manifest = json.loads((PACKAGE / "dependency-manifest.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(manifest)

    def test_acceptance_suite_schema_and_suite(self):
        schema = json.loads((PACKAGE / "acceptance-suite.schema.json").read_text(encoding="utf-8"))
        suite = json.loads((PACKAGE / "acceptance-suite.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(suite)

    def test_dependency_source_discovery_rejects_invalid_observation_date(self):
        schema = json.loads((PACKAGE / "dependency-manifest.schema.json").read_text(encoding="utf-8"))
        manifest = json.loads((PACKAGE / "dependency-manifest.json").read_text(encoding="utf-8"))
        manifest["source_discovery"]["observed_at"] = "not-a-date"
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        self.assertTrue(list(validator.iter_errors(manifest)))

    def test_all_contract_json_files_parse(self):
        files = [
            "dependency-manifest.json",
            "dependency-manifest.schema.json",
            "claim.schema.json",
            "evidence.schema.json",
            "verification-receipt.schema.json",
            "bias-profile.schema.json",
            "reliability-verdict.schema.json",
            "verdict-rules.json",
            "acceptance-suite.json",
            "acceptance-suite.schema.json",
        ]
        for name in files:
            with self.subTest(name=name):
                json.loads((PACKAGE / name).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
