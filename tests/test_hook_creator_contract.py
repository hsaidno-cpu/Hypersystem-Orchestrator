"""Static structural tests for the proposed Hook Creator handoff contract."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HookCreatorContractTests(unittest.TestCase):
    def test_handoff_schema_is_design_only_and_covers_twenty_one_types(self):
        schema = json.loads((ROOT / "contracts" / "hso-hook-creator-handoff.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "HSO Hook Creator Handoff Envelope")
        self.assertEqual(len(schema["oneOf"]), 2)
        request = schema["$defs"]["request"]
        result = schema["$defs"]["result"]
        hook_types = schema["$defs"]["hook"]["properties"]["hook_type"]["enum"]
        self.assertEqual(len(hook_types), 21)
        self.assertEqual(request["properties"]["plugin_key"]["const"], "hook-creator-studio")
        self.assertEqual(result["properties"]["plugin_key"]["const"], "hook-creator-studio")
        self.assertEqual(schema["$defs"]["hook"]["properties"]["quality_score"]["maximum"], 40)
        self.assertEqual(schema["$defs"]["hook"]["properties"]["score_basis"]["const"], "HEURISTIC_NOT_PERFORMANCE_PREDICTION")
