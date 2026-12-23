"""Static structural and JSON Schema tests for the proposed Hook Creator handoff contract."""
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts" / "hso-hook-creator-handoff.schema.json"


def minimal_hook(hook_type):
    return {
        "hook_type": hook_type,
        "hook_text": f"Opening for {hook_type}",
        "mechanism": "Clear curiosity gap",
        "audience_fit": "Matches the supplied audience",
        "continuation": "Pays off the opening without a misleading claim",
        "claim_check": {"status": "none", "notes": "No factual claim"},
        "quality_score": 24,
        "score_basis": "HEURISTIC_NOT_PERFORMANCE_PREDICTION",
    }


def result_envelope(mode, hooks=None, **extra):
    value = {
        "schema_version": "1.0.0",
        "message_type": "HOOK_CREATION_RESULT",
        "request_id": "request-001",
        "plugin_key": "hook-creator-studio",
        "package_version": "0.1.0",
        "result_status": "complete",
        "mode": mode,
        "hooks": hooks or [],
        "limitations": [],
    }
    value.update(extra)
    return value


class HookCreatorContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema)
        cls.hook_types = cls.schema["$defs"]["hook"]["properties"]["hook_type"]["enum"]

    def test_schema_is_valid_and_covers_twenty_one_hook_types(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(self.schema["title"], "HSO Hook Creator Handoff Envelope")
        self.assertEqual(len(self.schema["oneOf"]), 2)
        self.assertEqual(len(self.hook_types), 21)
        self.assertEqual(
            self.schema["$defs"]["request"]["properties"]["plugin_key"]["const"],
            "hook-creator-studio",
        )
        self.assertEqual(
            self.schema["$defs"]["result"]["properties"]["plugin_key"]["const"],
            "hook-creator-studio",
        )
        self.assertEqual(self.schema["$defs"]["hook"]["properties"]["quality_score"]["maximum"], 40)
        self.assertEqual(
            self.schema["$defs"]["hook"]["properties"]["score_basis"]["const"],
            "HEURISTIC_NOT_PERFORMANCE_PREDICTION",
        )

    def test_quick_request_mode_is_accepted(self):
        request = {
            "schema_version": "1.0.0",
            "message_type": "HOOK_CREATION_REQUEST",
            "request_id": "request-quick",
            "plugin_key": "hook-creator-studio",
            "package_version": "0.1.0",
            "mode": "quick",
            "brief": {"topic": "Testing"},
        }
        self.validator.validate(request)

        quick_result = result_envelope(
            "quick",
            [minimal_hook("curiosity"), minimal_hook("question"), minimal_hook("benefit")],
        )
        self.validator.validate(quick_result)
        quick_result["hooks"].pop()
        self.assertFalse(self.validator.is_valid(quick_result))

    def test_targeted_request_requires_nonempty_machine_readable_targets(self):
        request = {
            "schema_version": "1.0.0",
            "message_type": "HOOK_CREATION_REQUEST",
            "request_id": "request-targeted",
            "plugin_key": "hook-creator-studio",
            "package_version": "0.1.0",
            "mode": "targeted",
            "brief": {"topic": "Testing"},
        }
        self.assertFalse(self.validator.is_valid(request))
        request["brief"]["requested_hook_types"] = ["curiosity"]
        self.validator.validate(request)

        result = result_envelope(
            "targeted",
            [minimal_hook("curiosity")],
            requested_hook_types=["curiosity"],
        )
        self.validator.validate(result)

    def test_complete_all_21_requires_exactly_one_of_every_hook_type(self):
        hooks = [minimal_hook(hook_type) for hook_type in self.hook_types]
        complete = result_envelope("all-21", hooks)
        self.validator.validate(complete)

        self.assertFalse(self.validator.is_valid(result_envelope("all-21")))
        duplicate = result_envelope("all-21", hooks[:-1] + [minimal_hook(self.hook_types[0])])
        self.assertFalse(self.validator.is_valid(duplicate))

    def test_complete_experiment_requires_two_to_five_structured_variants_and_exposure(self):
        experiment = result_envelope(
            "experiment",
            experiment_plan={
                "hypothesis": "A direct benefit-led opening improves qualified engagement.",
                "variants": [
                    {"variant_id": "control", "hook_type": "curiosity", "hook_text": "A curiosity-led opening"},
                    {"variant_id": "treatment", "hook_type": "benefit", "hook_text": "A benefit-led opening"},
                ],
                "primary_metric": "qualified click-through rate",
                "guardrail_metrics": ["bounce rate"],
                "controlled_variables": ["audience segment", "placement", "offer", "measurement window"],
                "exposure_context": {
                    "platform": "Example platform",
                    "placement": "Feed placement",
                    "audience_segment": "Same eligible audience segment",
                    "allocation_method": "Randomized 50/50 split",
                    "measurement_window": "Seven days",
                },
                "confounders": [],
            },
        )
        self.validator.validate(experiment)

        self.assertFalse(self.validator.is_valid(result_envelope("experiment")))

        one_variant = json.loads(json.dumps(experiment))
        one_variant["experiment_plan"]["variants"].pop()
        self.assertFalse(self.validator.is_valid(one_variant))

        missing_exposure = json.loads(json.dumps(experiment))
        del missing_exposure["experiment_plan"]["exposure_context"]["placement"]
        self.assertFalse(self.validator.is_valid(missing_exposure))

        six_variants = json.loads(json.dumps(experiment))
        six_variants["experiment_plan"]["variants"] *= 3
        self.assertFalse(self.validator.is_valid(six_variants))


if __name__ == "__main__":
    unittest.main()
