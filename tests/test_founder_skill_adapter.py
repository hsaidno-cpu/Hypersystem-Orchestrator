"""Regression tests for the HSO Founder Skill adapter contract (stdlib only)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations" / "founder-skill"))

import adapter


def financial_spec():
    return {
        "business": "Example business",
        "unit": "unit",
        "price": "6,50",
        "variable": [{"label": "materials", "cost": "1,25"}],
        "fixed_monthly": [{"label": "rent", "cost": "1.000,00"}],
        "startup": [],
        "days_per_month": 30,
        "capacity_per_day": 100,
        "plan_per_day": 50,
    }


class LocaleAndFinanceTests(unittest.TestCase):
    def test_id_locale_parses_decimal_and_thousands_separators(self):
        self.assertEqual(adapter.parse_number("6,50", "id-ID"), adapter.Decimal("6.50"))
        self.assertEqual(adapter.parse_number("1.234,56", "id-ID"), adapter.Decimal("1234.56"))

    def test_en_locale_parses_decimal_and_thousands_separators(self):
        self.assertEqual(adapter.parse_number("6.50", "en-US"), adapter.Decimal("6.50"))
        self.assertEqual(adapter.parse_number("1,234.56", "en-US"), adapter.Decimal("1234.56"))

    def test_comma_decimal_cannot_be_silently_interpreted_as_thousands(self):
        with self.assertRaises(adapter.AdapterError):
            adapter.parse_number("6,50", "en-US")

    def test_nan_infinity_and_boolean_are_rejected(self):
        for value in ("NaN", "Infinity", "-Infinity", True):
            with self.subTest(value=value):
                with self.assertRaises(adapter.AdapterError):
                    adapter.parse_number(value, "id-ID")

    def test_all_cost_categories_must_be_explicit(self):
        spec = financial_spec()
        del spec["startup"]
        with self.assertRaisesRegex(adapter.AdapterError, "startup"):
            adapter.canonicalize_financial_spec(spec, "id-ID", "IDR")

    def test_explicit_empty_startup_costs_are_allowed_but_not_inferred(self):
        got = adapter.canonicalize_financial_spec(financial_spec(), "id-ID", "IDR")
        self.assertEqual(got["price"], 6.5)
        self.assertEqual(got["variable"][0]["cost"], 1.25)
        self.assertEqual(got["fixed_monthly"][0]["cost"], 1000.0)
        self.assertEqual(got["startup"], [])

    def test_negative_cost_is_rejected(self):
        spec = financial_spec()
        spec["variable"][0]["cost"] = "-0,01"
        with self.assertRaises(adapter.AdapterError):
            adapter.canonicalize_financial_spec(spec, "id-ID", "IDR")

    def test_missing_cost_value_is_not_zero_filled(self):
        spec = financial_spec()
        del spec["fixed_monthly"][0]["cost"]
        with self.assertRaises(adapter.AdapterError):
            adapter.canonicalize_financial_spec(spec, "id-ID", "IDR")

    def test_ramp_requires_twelve_values_and_finite_nonnegative_values(self):
        spec = financial_spec()
        spec.pop("plan_per_day")
        spec["ramp_per_day"] = [1] * 11
        with self.assertRaises(adapter.AdapterError):
            adapter.canonicalize_financial_spec(spec, "id-ID", "IDR")
        spec["ramp_per_day"] = [1] * 11 + ["Infinity"]
        with self.assertRaises(adapter.AdapterError):
            adapter.canonicalize_financial_spec(spec, "id-ID", "IDR")


class SimulationAndPricingTests(unittest.TestCase):
    def test_panel_evidence_never_becomes_real_customer_evidence(self):
        panel = adapter.simulated_evidence({"buy_rate": 0.7}, "run-1", "a" * 64)
        self.assertEqual(panel["evidence_class"], "SIMULATED")
        self.assertEqual(panel["real_customer_count"], 0)
        self.assertTrue(panel["not_customer_evidence"])

    def test_panel_runs_receive_unique_run_ids(self):
        self.assertNotEqual(adapter.create_run_id(), adapter.create_run_id())

    def test_price_answers_use_locale_normalization_and_ordering(self):
        rows = [{
            "id": "P%03d" % i,
            "buys": True,
            "price_too_cheap": "2,00",
            "price_cheap": "3,50",
            "price_expensive": "5,00",
            "price_too_expensive": "7,00",
        } for i in range(1, 6)]
        normalized = adapter.normalize_price_answers(rows, "id-ID")
        self.assertEqual(normalized[0]["price_cheap"], 3.5)
        self.assertEqual(len(normalized), 5)

    def test_pricing_requires_exact_simulation_run_provenance(self):
        manifest = {
            "run_id": "00000000-0000-4000-8000-000000000001",
            "persona_ids": ["P%03d" % i for i in range(1, 6)],
            "pitch_sha256": "a" * 64,
            "customer_sha256": "b" * 64,
        }
        answers = [{
            "id": pid,
            "simulation_run_id": manifest["run_id"],
            "pitch_sha256": manifest["pitch_sha256"],
            "customer_sha256": manifest["customer_sha256"],
            "buys": True,
            "price_too_cheap": 2, "price_cheap": 3, "price_expensive": 4, "price_too_expensive": 5,
        } for pid in manifest["persona_ids"]]
        result = adapter.verify_simulated_price_provenance(answers, manifest)
        self.assertEqual(result["evidence_class"], "SIMULATED")
        self.assertEqual(result["sample_count"], 5)
        answers[0]["simulation_run_id"] = "00000000-0000-4000-8000-000000000002"
        with self.assertRaisesRegex(adapter.AdapterError, "stale or cross-run"):
            adapter.verify_simulated_price_provenance(answers, manifest)

    def test_price_answers_reject_out_of_order_and_duplicate_ids(self):
        rows = [{
            "id": "P%03d" % i,
            "buys": False,
            "price_too_cheap": 5,
            "price_cheap": 4,
            "price_expensive": 6,
            "price_too_expensive": 7,
        } for i in range(1, 6)]
        with self.assertRaises(adapter.AdapterError):
            adapter.normalize_price_answers(rows, "en-US")
        rows = [{
            "id": "P001",
            "buys": True,
            "price_too_cheap": 1,
            "price_cheap": 2,
            "price_expensive": 3,
            "price_too_expensive": 4,
        } for _ in range(5)]
        with self.assertRaises(adapter.AdapterError):
            adapter.normalize_price_answers(rows, "en-US")


class VerdictAndRoutingTests(unittest.TestCase):
    def test_missing_panel_means_incomplete_not_profitable(self):
        result = adapter.derive_readiness({
            "contribution": 3.0, "year1_profit": 1000, "breakeven_per_day": 10,
            "capacity_per_day": 100,
        }, None)
        self.assertEqual(result["projection_status"], "INCOMPLETE_INPUTS")
        self.assertIsNone(result["readiness_verdict"])

    def test_simulated_pass_is_only_projected_pass_and_market_validation_pending(self):
        result = adapter.derive_readiness({
            "contribution": 3.0, "year1_profit": 1000, "breakeven_per_day": 10,
            "capacity_per_day": 100,
        }, {
            "evidence_class": "SIMULATED", "not_customer_evidence": True,
            "complete": True, "answered": 100, "dealt": 100, "buy_rate": 0.70,
        })
        self.assertEqual(result["projection_status"], "PROJECTED_ECONOMICS_PASS")
        self.assertEqual(result["real_market_status"], "REAL_MARKET_VALIDATION_PENDING")
        self.assertIsNone(result["readiness_verdict"])

    def test_undefined_break_even_fails_even_without_capacity_limit(self):
        result = adapter.derive_readiness({
            "contribution": 3.0, "year1_profit": 1000,
            "breakeven_per_day": None,
        }, {
            "evidence_class": "SIMULATED", "not_customer_evidence": True,
            "complete": True, "answered": 100, "dealt": 100, "buy_rate": 0.70,
        })
        self.assertEqual(result["projection_status"], "PROJECTED_ECONOMICS_FAIL")
        self.assertIn("break-even is undefined or infinite", result["failed_checks"])

    def test_non_simulated_panel_is_rejected_as_market_proof(self):
        with self.assertRaises(adapter.AdapterError):
            adapter.derive_readiness({
                "contribution": 3.0, "year1_profit": 1000, "breakeven_per_day": 10,
            }, {"evidence_class": "OBSERVED_CUSTOMER_EVIDENCE", "buy_rate": 0.9})

    def test_partial_panel_cannot_pass_projection_gate(self):
        result = adapter.derive_readiness({
            "contribution": 3.0, "year1_profit": 1000, "breakeven_per_day": 10,
        }, {
            "evidence_class": "SIMULATED", "not_customer_evidence": True,
            "complete": False, "answered": 90, "dealt": 100, "buy_rate": 0.95,
        })
        self.assertEqual(result["projection_status"], "INCOMPLETE_INPUTS")

    def test_panel_aggregator_rejects_stale_run_and_pitch(self):
        manifest = {
            "run_id": "00000000-0000-4000-8000-000000000001",
            "persona_ids": ["P001", "P002"],
            "pitch_sha256": "a" * 64,
            "customer_sha256": "b" * 64,
            "dealt": 2,
        }
        stale = [{
            "id": "P001", "simulation_run_id": "00000000-0000-4000-8000-000000000002",
            "pitch_sha256": "a" * 64, "customer_sha256": "b" * 64,
            "buys": True, "reason_code": "need", "reason": "relevant",
        }]
        with self.assertRaisesRegex(adapter.AdapterError, "stale or cross-run"):
            adapter.aggregate_simulated_panel(manifest, stale)

    def test_panel_aggregator_tags_full_results_simulated_and_never_customers(self):
        manifest = {
            "run_id": "00000000-0000-4000-8000-000000000001",
            "persona_ids": ["P001", "P002"],
            "pitch_sha256": "a" * 64,
            "customer_sha256": "b" * 64,
            "dealt": 2,
        }
        answers = [{
            "id": pid, "simulation_run_id": manifest["run_id"],
            "pitch_sha256": manifest["pitch_sha256"], "customer_sha256": manifest["customer_sha256"],
            "buys": yes, "reason_code": "need", "reason": "relevant",
        } for pid, yes in (("P001", True), ("P002", False))]
        result = adapter.aggregate_simulated_panel(manifest, answers)
        self.assertTrue(result["complete"])
        self.assertEqual(result["buy_rate"], 0.5)
        self.assertEqual(result["real_customer_count"], 0)
        self.assertEqual(result["evidence_class"], "SIMULATED")

    def test_compiler_verdict_is_replaced_not_trusted(self):
        source = """# Plan

**Verdict: Profitable**

Some projected numbers.
"""
        masked = adapter.mask_upstream_compiler_verdict(source)
        self.assertNotIn("Verdict: Profitable", masked)
        self.assertIn("UPSTREAM VERDICT UNTRUSTED", masked)

    def test_growthforge_route_has_single_existing_owner_and_no_runtime_claim(self):
        route = adapter.route_skill("founder-cfo")
        self.assertEqual(route["growthforge_owner"], "growthforge-business-os")
        self.assertEqual(route["primary_owner"], "financial-modeling-unit-economics")
        self.assertFalse(route["runtime_callable"])
        self.assertEqual(route["execution_mode"], "INSTRUCTION_ROUTING_ONLY")

    def test_only_four_skills_resolve_to_python_executors(self):
        self.assertEqual(adapter.resolve_executor("founder-cfo"), "unit-economics")
        self.assertEqual(adapter.resolve_executor("founder-consumer"), "consumer-panel")
        self.assertEqual(adapter.resolve_executor("founder-pricing"), "van-westendorp")
        self.assertEqual(adapter.resolve_executor("founder-plan"), "business-plan-compiler")
        self.assertIsNone(adapter.resolve_executor("founder-board"))

    def test_unknown_skill_cannot_be_routed(self):
        with self.assertRaises(adapter.AdapterError):
            adapter.route_skill("made-up-skill")


class SandboxFailClosedTests(unittest.TestCase):
    def test_unpinned_image_is_rejected(self):
        with self.assertRaises(adapter.AdapterError):
            adapter.OciSandboxProvider(image="python:3.12")

    def test_unconfigured_provider_has_no_host_fallback(self):
        provider = adapter.OciSandboxProvider()
        self.assertFalse(provider.configured)
        with self.assertRaisesRegex(adapter.AdapterError, "host execution fallback is forbidden"):
            provider._run_container("unit-economics", Path("."), Path("/tmp/input"), Path("/tmp/output"), [])

    def test_executor_requires_scoped_gov01_approval_verifier(self):
        provider = adapter.OciSandboxProvider()
        with self.assertRaisesRegex(adapter.AdapterError, "GOV-01 approval verifier is required"):
            provider.execute("unit-economics", {}, Path("."))

    def test_action_approval_is_bound_to_exact_scope_and_ci_head(self):
        payload = {"action_id": "FSK-EXEC-001", "skill_id": "founder-cfo", "numbers": {"price": 1}}
        head = "a" * 40
        image = "ghcr.io/example/founder-skill-runner@sha256:" + "c" * 64
        host_id = "hso-sandbox-host-01"
        approval = {
            "action_id": "FSK-EXEC-001",
            "target_repository": "hsaidno-cpu/Hypersystem-Orchestrator",
            "target_path": "plugins/founder-skill/skills/founder-cfo/unit_economics.py",
            "target_executor": "unit-economics",
            "skill_id": "founder-cfo",
            "source_commit_sha": adapter.UPSTREAM_COMMIT,
            "hso_branch": "feat/founder-skill-adoption-20261208",
            "hso_head_sha": head,
            "hso_base_sha": "b" * 40,
            "scope_digest": adapter.execution_scope_digest("unit-economics", payload, image, host_id),
            "ci_evidence": {"run_id": 123, "conclusion": "success", "head_sha": head},
            "expires_at": "2026-12-08T23:59:59Z",
            "nonce": "0123456789abcdef",
            "approved_by": "GOV-01",
            "runner_image": image,
            "execution_host_id": host_id,
        }
        approval["scope_digest"] = adapter.execution_scope_digest("unit-economics", payload, image, host_id)
        self.assertEqual(adapter.validate_scoped_approval("unit-economics", payload, approval, lambda _: True, image, host_id), "FSK-EXEC-001")
        approval["scope_digest"] = "0" * 64
        with self.assertRaisesRegex(adapter.AdapterError, "scope digest"):
            adapter.validate_scoped_approval("unit-economics", payload, approval, lambda _: True, image, host_id)

    def test_approval_verifier_failure_is_fail_closed(self):
        payload = {"action_id": "FSK-EXEC-002", "skill_id": "founder-cfo"}
        head = "a" * 40
        image = "ghcr.io/example/founder-skill-runner@sha256:" + "c" * 64
        host_id = "hso-sandbox-host-01"
        approval = {
            "action_id": "FSK-EXEC-002",
            "target_repository": "hsaidno-cpu/Hypersystem-Orchestrator",
            "target_path": "plugins/founder-skill/skills/founder-cfo/unit_economics.py",
            "target_executor": "unit-economics",
            "skill_id": "founder-cfo",
            "source_commit_sha": adapter.UPSTREAM_COMMIT,
            "hso_branch": "feat/founder-skill-adoption-20261208",
            "hso_head_sha": head,
            "hso_base_sha": "b" * 40,
            "scope_digest": adapter.execution_scope_digest("unit-economics", payload, image, host_id),
            "ci_evidence": {"run_id": 123, "conclusion": "success", "head_sha": head},
            "expires_at": "2026-12-08T23:59:59Z",
            "nonce": "0123456789abcdef",
            "approved_by": "GOV-01",
            "runner_image": image,
            "execution_host_id": host_id,
        }
        with self.assertRaisesRegex(adapter.AdapterError, "did not accept"):
            adapter.validate_scoped_approval("unit-economics", payload, approval, lambda _: False, image, host_id)

    def test_non_allowlisted_executor_is_rejected(self):
        provider = adapter.OciSandboxProvider()
        with self.assertRaises(adapter.AdapterError):
            provider.execute("arbitrary-python", {}, Path("."))


if __name__ == "__main__":
    unittest.main()
