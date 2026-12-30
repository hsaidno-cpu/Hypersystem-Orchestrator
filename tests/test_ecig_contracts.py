"""Contract-only validation for ECIG interchange artifacts."""
from __future__ import annotations
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"
EXAMPLES = ROOT / "examples" / "ecig"

def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

class ECIGContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {
            "manifest": load_json(CONTRACTS / "ecig-interchange-manifest.schema.json"),
            "receipt": load_json(CONTRACTS / "ecig-interchange-receipt.schema.json"),
            "adapter": load_json(CONTRACTS / "ecig-format-adapter.schema.json"),
        }
        for schema in cls.schemas.values():
            Draft202012Validator.check_schema(schema)

    def test_all_examples_validate(self):
        files = {
            "manifest": "interchange-manifest.example.json",
            "receipt": "interchange-receipt.example.json",
            "adapter": "format-adapter.example.json",
        }
        for name, filename in files.items():
            with self.subTest(contract=name):
                Draft202012Validator(self.schemas[name]).validate(load_json(EXAMPLES / filename))

    def test_manifest_rejects_authority_and_enabled_state(self):
        payload = load_json(EXAMPLES / "interchange-manifest.example.json")
        payload["approval_grant"] = {"scope": ["repository.write"]}
        with self.assertRaises(ValidationError):
            Draft202012Validator(self.schemas["manifest"]).validate(payload)
        payload = load_json(EXAMPLES / "interchange-manifest.example.json")
        payload["lifecycle"]["stage"] = "ENABLED"
        with self.assertRaises(ValidationError):
            Draft202012Validator(self.schemas["manifest"]).validate(payload)

    def test_receipt_cannot_claim_authorization_execution_or_verification(self):
        validator = Draft202012Validator(self.schemas["receipt"])
        for field in ("approval_granted", "external_execution_performed", "hso_registry_write_performed"):
            payload = load_json(EXAMPLES / "interchange-receipt.example.json")
            payload["authority_boundary"][field] = True
            with self.subTest(field=field), self.assertRaises(ValidationError):
                validator.validate(payload)
        payload = load_json(EXAMPLES / "interchange-receipt.example.json")
        payload["authority_boundary"]["verification_claim"] = "VERIFIED"
        with self.assertRaises(ValidationError):
            validator.validate(payload)

    def test_adapter_permission_declaration_is_not_a_grant(self):
        payload = load_json(EXAMPLES / "format-adapter.example.json")
        payload["permission_declarations"]["declaration_only"] = False
        with self.assertRaises(ValidationError):
            Draft202012Validator(self.schemas["adapter"]).validate(payload)
        payload = load_json(EXAMPLES / "format-adapter.example.json")
        payload["authority_transfer"] = True
        with self.assertRaises(ValidationError):
            Draft202012Validator(self.schemas["adapter"]).validate(payload)

if __name__ == "__main__":
    unittest.main()
