"""JSON Schema conformance and negative tests for the Founder Skill adapter contracts."""
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "integrations" / "founder-skill" / "contracts"
INVOCATION_SCHEMA = json.loads((CONTRACTS / "invocation.schema.json").read_text(encoding="utf-8"))
RECEIPT_SCHEMA = json.loads((CONTRACTS / "receipt.schema.json").read_text(encoding="utf-8"))


class FounderSkillSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Draft202012Validator.check_schema(INVOCATION_SCHEMA)
        Draft202012Validator.check_schema(RECEIPT_SCHEMA)
        cls.invocation = Draft202012Validator(INVOCATION_SCHEMA)
        cls.receipt = Draft202012Validator(RECEIPT_SCHEMA)

    def valid_invocation(self):
        head = "a" * 40
        image = "ghcr.io/hso/founder-skill-runner@sha256:" + "b" * 64
        host = "hso-sandbox-oci-01"
        return {
            "contract_version": "HSO-FSK-INVOCATION/1.0.0",
            "action_id": "FSK-EXEC-001",
            "run_id": "00000000-0000-4000-8000-000000000001",
            "capability_id": "founder-cfo",
            "executor_id": "unit-economics",
            "source_commit": "fd9385b0cfe1b96bebce3898fbd506d73eff5a9d",
            "number_locale": "id-ID",
            "currency": "IDR",
            "input": {"business": "Sample", "price": "6,50"},
            "approval_receipt": {
                "action_id": "FSK-EXEC-001",
                "target_repository": "hsaidno-cpu/Hypersystem-Orchestrator",
                "target_path": "plugins/founder-skill/skills/founder-cfo/unit_economics.py",
                "target_executor": "unit-economics",
                "capability_id": "founder-cfo",
                "source_commit_sha": "fd9385b0cfe1b96bebce3898fbd506d73eff5a9d",
                "hso_branch": "feat/founder-skill-adoption-20261208",
                "hso_head_sha": head,
                "hso_base_sha": "c" * 40,
                "scope_digest": "d" * 64,
                "ci_evidence": {"run_id": 123, "conclusion": "success", "head_sha": head},
                "expires_at": "2026-12-09T00:00:00Z",
                "nonce": "0123456789abcdef",
                "approved_by": "GOV-01",
                "runner_image": image,
                "execution_host_id": host
            }
        }

    def valid_receipt(self):
        return {
            "receipt_version": "HSO-FSK-EXECUTION-RECEIPT/1.0.0",
            "adapter_id": "growthforge-founder-skill-methodology-source",
            "action_id": "FSK-EXEC-001",
            "capability_id": "founder-cfo",
            "run_id": "00000000-0000-4000-8000-000000000001",
            "executor_id": "unit-economics",
            "source": {
                "repository": "Jakeschincariol/founder-skill",
                "commit_sha": "fd9385b0cfe1b96bebce3898fbd506d73eff5a9d"
            },
            "input_sha256": "a" * 64,
            "result_sha256": "b" * 64,
            "evidence_class": "COMPUTED",
            "sandbox": {
                "provider": "OCI",
                "network": "NONE",
                "source_mount": "READ_ONLY",
                "input_mount": "READ_ONLY",
                "output_mount": "WRITABLE_EPHEMERAL",
                "capabilities": "DROPPED_ALL",
                "no_new_privileges": True,
                "host_fallback": False
            },
            "independent_verification": "NOT_RUN",
            "host_native_acceptance": "NOT_RUN",
            "execution_host_id": "hso-sandbox-oci-01",
            "runner_image": "ghcr.io/hso/founder-skill-runner@sha256:" + "c" * 64,
            "approval": {
                "approved_by": "GOV-01",
                "hso_branch": "feat/founder-skill-adoption-20261208",
                "hso_head_sha": "d" * 40,
                "hso_base_sha": "e" * 40,
                "ci_run_id": 123,
                "scope_digest": "f" * 64,
                "expires_at": "2026-12-09T00:00:00Z",
                "nonce_sha256": "1" * 64
            }
        }

    def test_invocation_schema_validates_fully_scoped_request(self):
        self.invocation.validate(self.valid_invocation())

    def test_invocation_rejects_wrong_skill_executor_pair(self):
        data = self.valid_invocation()
        data["executor_id"] = "business-plan-compiler"
        with self.assertRaises(Exception):
            self.invocation.validate(data)

    def test_invocation_rejects_missing_runner_host_and_approval(self):
        data = self.valid_invocation()
        del data["approval_receipt"]["runner_image"]
        del data["approval_receipt"]["execution_host_id"]
        del data["approval_receipt"]["nonce"]
        with self.assertRaises(Exception):
            self.invocation.validate(data)

    def test_invocation_rejects_unverified_evidence_class_as_origin(self):
        data = self.valid_invocation()
        data["evidence_class"] = "INDEPENDENTLY_VERIFIED"
        with self.assertRaises(Exception):
            self.invocation.validate(data)

    def test_execution_receipt_schema_validates_bound_approval_and_sandbox(self):
        self.receipt.validate(self.valid_receipt())

    def test_execution_receipt_rejects_unbound_or_missing_approval(self):
        data = self.valid_receipt()
        data["approval"]["hso_head_sha"] = "not-a-commit"
        with self.assertRaises(Exception):
            self.receipt.validate(data)
        data = self.valid_receipt()
        del data["approval"]
        with self.assertRaises(Exception):
            self.receipt.validate(data)

    def test_execution_receipt_rejects_host_python_fallback(self):
        data = self.valid_receipt()
        data["sandbox"]["host_fallback"] = True
        with self.assertRaises(Exception):
            self.receipt.validate(data)


if __name__ == "__main__":
    unittest.main()
