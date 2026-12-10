"""Static contract tests for the HSAR-HBB proposal; not runtime or field validation."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "contracts" / "hsar-hbb"
SCHEMA_NAMES = (
    "claim.schema.json",
    "evidence.schema.json",
    "verification-receipt.schema.json",
    "bias-profile.schema.json",
    "reliability-verdict.schema.json",
)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_contract_verdict(signals, rules, pass_requirements_satisfied=False):
    """Test oracle for precedence and positive acceptance evidence; not a production HBB engine."""
    signal_set = set(signals)
    for key, verdict in (
        ("hard_block_conditions", "BLOCK"),
        ("insufficient_evidence_conditions", "INCONCLUSIVE"),
        ("conditional_conditions", "CONDITIONAL"),
    ):
        known = {item["code"] for item in rules[key]}
        if signal_set & known:
            return verdict
    return "PASS" if pass_requirements_satisfied else "INCONCLUSIVE"


class HsarHbbContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {
            name: load_json(PACKAGE / name)
            for name in SCHEMA_NAMES
        }
        for schema in cls.schemas.values():
            Draft202012Validator.check_schema(schema)

    def validator(self, schema_name):
        return Draft202012Validator(
            self.schemas[schema_name],
            format_checker=FormatChecker(),
        )

    def test_all_json_schemas_are_valid_draft_2020_12(self):
        self.assertEqual(set(self.schemas), set(SCHEMA_NAMES))

    def test_claim_register_example_matches_schema(self):
        payload = load_json(PACKAGE / "examples" / "claim-register.example.json")
        self.validator("claim.schema.json").validate(payload)

    def test_claim_register_rejects_bad_frozen_report_digest(self):
        payload = load_json(PACKAGE / "examples" / "claim-register.example.json")
        payload["frozen_report"]["sha256"] = "not-a-sha"
        with self.assertRaises(ValidationError):
            self.validator("claim.schema.json").validate(payload)

    def test_claim_register_requires_calibration_reference_when_labelled_calibrated(self):
        payload = load_json(PACKAGE / "examples" / "claim-register.example.json")
        claim = payload["claims"][0]
        claim["confidence_label"] = "CALIBRATED"
        claim["reported_confidence"] = 0.91
        claim["confidence_calibration_ref"] = None
        with self.assertRaises(ValidationError):
            self.validator("claim.schema.json").validate(payload)

    def test_evidence_manifest_example_matches_schema(self):
        payload = load_json(PACKAGE / "examples" / "evidence-manifest.example.json")
        self.validator("evidence.schema.json").validate(payload)

    def test_evidence_manifest_rejects_malformed_content_digest(self):
        payload = load_json(PACKAGE / "examples" / "evidence-manifest.example.json")
        payload["evidence"][0]["content_sha256"] = "bad"
        with self.assertRaises(ValidationError):
            self.validator("evidence.schema.json").validate(payload)

    def test_verification_receipt_example_matches_schema(self):
        payload = load_json(PACKAGE / "examples" / "verification-receipt.example.json")
        self.validator("verification-receipt.schema.json").validate(payload)

    def test_receipt_requires_digest_and_explicit_independence_observations(self):
        payload = load_json(PACKAGE / "examples" / "verification-receipt.example.json")
        del payload["independence_check"]["blind_first_pass"]
        with self.assertRaises(ValidationError):
            self.validator("verification-receipt.schema.json").validate(payload)

    def test_dependency_manifest_is_explicitly_proposal_only(self):
        manifest = load_json(PACKAGE / "dependency-manifest.json")
        self.assertEqual(manifest["lifecycle_state"], "PROPOSAL_ONLY")
        self.assertEqual(manifest["runtime_state"], "NOT_REGISTERED")
        self.assertEqual(manifest["capability_statuses"]["source_repository"], "NOT_IDENTIFIED")
        self.assertGreaterEqual(len(manifest["dependencies"]), 1)

    def test_dependency_versions_are_not_invented(self):
        manifest = load_json(PACKAGE / "dependency-manifest.json")
        for dependency in manifest["dependencies"]:
            self.assertIsNone(dependency["version"])
            self.assertEqual(dependency["version_state"], "NOT_PINNED")
            self.assertEqual(dependency["runtime_state"], "NOT_VERIFIED")

    def test_source_owner_is_identified_but_canonical_repository_is_not(self):
        manifest = load_json(PACKAGE / "dependency-manifest.json")
        discovery = manifest["source_discovery"]
        self.assertEqual(discovery["source_owner"], "Hary Saidno")
        self.assertEqual(discovery["package"]["version"], "0.6.7")
        self.assertEqual(discovery["package"]["scope"], "USER")
        self.assertEqual(discovery["package"]["discoverability"], "PRIVATE")
        self.assertEqual(discovery["canonical_github_source_repository"], "NOT_IDENTIFIED")

    def test_hso_pr_66_version_drift_is_explicit(self):
        manifest = load_json(PACKAGE / "dependency-manifest.json")
        integration = manifest["source_discovery"]["hso_catalog_integration"]
        self.assertEqual(integration["pull_request"], 66)
        self.assertEqual(integration["source_state"], "pending_repository")
        self.assertEqual(integration["catalog_package_version"], "0.6.1")
        self.assertEqual(integration["current_package_version"], "0.6.7")
        self.assertEqual(integration["version_reconciliation"], "STALE_CATALOG_METADATA")

    def test_receipt_hash_canonicalization_is_explicit_and_unsigned_is_not_authentic(self):
        payload = load_json(PACKAGE / "examples" / "verification-receipt.example.json")
        integrity = payload["receipt_integrity"]
        self.assertEqual(integrity["canonicalization"], "RFC8785_JCS")
        self.assertEqual(integrity["hash_algorithm"], "SHA-256")
        self.assertEqual(integrity["signature_algorithm"], "NONE")
        self.assertEqual(integrity["signature_status"], "NOT_PRESENT")
        self.assertIn("/receipt_sha256", integrity["digest_scope"])
        self.assertIn("/receipt_integrity/signature", integrity["digest_scope"])

    def test_dependency_manifest_does_not_call_hbb_as_its_own_specialist(self):
        manifest = load_json(PACKAGE / "dependency-manifest.json")
        names = [item["skill_name"] for item in manifest["dependencies"]]
        self.assertNotIn("hsar-hbb", names)
        self.assertEqual(len(names), len(set(names)))

    def test_verdict_rules_make_hard_gates_non_compensable(self):
        rules = load_json(PACKAGE / "verdict-rules.json")
        self.assertTrue(rules["critical_gates_non_compensable"])
        self.assertFalse(rules["score_override_permitted"])
        self.assertEqual(
            rules["verdict_precedence"],
            ["BLOCK", "INCONCLUSIVE", "CONDITIONAL", "PASS"],
        )

    def test_acceptance_suite_cases_have_unique_ids_and_known_signals(self):
        suite = load_json(PACKAGE / "acceptance-suite.json")
        rules = load_json(PACKAGE / "verdict-rules.json")
        case_ids = [case["case_id"] for case in suite["cases"]]
        known_signals = {
            item["code"]
            for key in (
                "hard_block_conditions",
                "insufficient_evidence_conditions",
                "conditional_conditions",
            )
            for item in rules[key]
        }
        self.assertEqual(len(case_ids), len(set(case_ids)))
        for case in suite["cases"]:
            self.assertTrue(set(case["signals"]).issubset(known_signals))
            self.assertEqual(
                resolve_contract_verdict(case["signals"], rules, case["pass_requirements_satisfied"]),
                case["expected_verdict"],
                case["case_id"],
            )

    def test_high_score_does_not_override_a_critical_block(self):
        suite = load_json(PACKAGE / "acceptance-suite.json")
        case = next(item for item in suite["cases"] if item["case_id"] == "HBB-AC-024")
        self.assertEqual(case["advisory_score"], 97)
        rules = load_json(PACKAGE / "verdict-rules.json")
        self.assertEqual(resolve_contract_verdict(case["signals"], rules, case["pass_requirements_satisfied"]), "BLOCK")

    def test_synthetic_fixtures_are_never_described_as_ground_truth(self):
        suite = load_json(PACKAGE / "acceptance-suite.json")
        self.assertEqual(suite["execution_class"], "STATIC_CONTRACT_ONLY")
        self.assertEqual(suite["runtime_status"], "NOT_RUN")
        readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
        self.assertIn("not an HSAR source release", readme)
        self.assertIn("or runtime implementation", readme)

    def test_reliability_verdict_schema_requires_per_requirement_evidence_ledger(self):
        schema = self.schemas["reliability-verdict.schema.json"]
        self.assertIn("pass_requirements", schema["required"])
        ledger = schema["properties"]["pass_requirements"]
        self.assertGreaterEqual(ledger["minItems"], 1)
        item = ledger["items"]
        self.assertIn("evidence_refs", item["required"])
        self.assertIn("rationale", item["required"])

    def test_no_failure_signals_without_positive_acceptance_evidence_is_inconclusive(self):
        suite = load_json(PACKAGE / "acceptance-suite.json")
        case = next(item for item in suite["cases"] if item["case_id"] == "HBB-AC-031")
        rules = load_json(PACKAGE / "verdict-rules.json")
        self.assertEqual(
            resolve_contract_verdict(case["signals"], rules, case["pass_requirements_satisfied"]),
            "INCONCLUSIVE",
        )

    def test_hallucination_rate_excludes_contradicted_claims_from_its_denominator(self):
        rules = load_json(PACKAGE / "verdict-rules.json")
        metric = rules["metric_definitions"]["hallucination_rate"]
        self.assertEqual(metric["formula"], "100 * FABRICATED / (SUPPORTED + FABRICATED)")
        self.assertIn("CONTRADICTED claims are reported separately", metric["denominator"])
        self.assertIn("contradiction_rate", rules["metric_definitions"])

    def test_portable_skill_contains_all_eight_responsibility_contracts(self):
        skill = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
        for responsibility in range(1, 9):
            self.assertIn(f"HBB-0{responsibility}", skill)
        self.assertIn("No self-certification", skill)
        self.assertIn("INCONCLUSIVE", skill)
        self.assertIn("NOT_REGISTERED / NOT_INDEXED / NOT_CALLABLE", skill)


if __name__ == "__main__":
    unittest.main()
