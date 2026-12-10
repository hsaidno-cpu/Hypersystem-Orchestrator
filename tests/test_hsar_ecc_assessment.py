"""Unit tests for the read-only HSAR ECC artifact validator."""
from pathlib import Path
import unittest

from tools.validate_hsar_ecc_assessment import validate


class HsarEccAssessmentTests(unittest.TestCase):
    def test_artifacts_reconcile_and_activation_remains_disabled(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = validate(root)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["inventory_records"], 484)
        self.assertEqual(result["activation_authorized"], 0)
        self.assertEqual(result["validation_scope"], "STATIC_ARTIFACT_CONSISTENCY_ONLY")


if __name__ == "__main__":
    unittest.main()
