from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HsoHsarSomIntegrationContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.integration = json.loads(
            (ROOT / "contracts/hso-hsar-som-integration.schema.json").read_text(encoding="utf-8")
        )
        cls.som = json.loads(
            (ROOT / "contracts/hsar-som.schema.json").read_text(encoding="utf-8")
        )

    def test_contract_is_a_proposal_and_reuses_existing_som_receipt(self):
        self.assertEqual(self.integration["properties"]["contract_status"]["const"], "PROPOSED")
        self.assertEqual(self.integration["properties"]["integration_id"]["const"], "HSO-HSAR-SOM-001")
        self.assertEqual(
            self.integration["properties"]["decision_receipt"]["$ref"],
            "hsar-som.schema.json#/$defs/decision_receipt",
        )
        self.assertIn("decision_receipt", self.som["$defs"])

    def test_request_binds_task_scope_and_capability_graph(self):
        required = set(self.integration["properties"]["request"]["required"])
        self.assertTrue({
            "action_id", "task_digest", "task_scope_digest", "context_revision",
            "graph_revision", "graph_digest", "risk_level", "autonomy_gate",
            "required_capabilities", "governance_policy_ref",
        }.issubset(required))

    def test_hso_owns_final_decisions_and_som_cannot_grant_authority(self):
        boundary = self.integration["properties"]["authority_boundary"]["properties"]
        self.assertEqual(boundary["policy_authority"]["const"], "HSO_HACP")
        self.assertEqual(boundary["action_state_authority"]["const"], "HSO_HACP")
        self.assertEqual(boundary["approval_authority"]["const"], "GOV-01")
        self.assertEqual(boundary["execution_authority"]["const"], "HSO_HACP")
        self.assertEqual(boundary["final_verification_authority"]["const"], "HSO_CP07")
        self.assertEqual(boundary["som_execution_authorization"]["const"], "NOT_GRANTED")
        self.assertEqual(boundary["som_approval_state"]["const"], "UNCHANGED")
        self.assertEqual(boundary["som_permission_state"]["const"], "UNCHANGED")
        forbidden = set(boundary["som_must_not"]["const"])
        self.assertTrue({
            "CHANGE_ACTION_STATE", "ISSUE_APPROVAL", "CHANGE_PERMISSION",
            "DISPATCH_EXECUTION", "DECLARE_VERIFIED", "MODIFY_POLICY",
        }.issubset(forbidden))

    def test_rejected_validation_can_preserve_failed_checks(self):
        checks = self.integration["properties"]["validation"]["properties"]
        self.assertEqual(checks["receipt_digest_match"]["type"], "boolean")
        self.assertEqual(checks["signature_valid"]["type"], "boolean")
        self.assertEqual(checks["audit_anchor_valid"]["type"], "boolean")
        self.assertEqual(
            self.integration["allOf"][0]["then"]["properties"]["validation"]["properties"]["signature_valid"]["const"],
            True,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
