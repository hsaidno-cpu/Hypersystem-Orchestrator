"""Unit tests for the inventory validator's identity and governance rules."""
import json
import tempfile
import unittest
from pathlib import Path

from validate_hsar_ecc_full_inventory import validate


class InventoryValidatorTests(unittest.TestCase):
    def _fixture(self, root: Path) -> None:
        batch_dir = root / "catalog" / "hsar-ecc-review-batches"
        batch_dir.mkdir(parents=True)
        manifest = {
            "shard_plan": {
                "expected_shards": 1,
                "expected_rows_by_shard": {"001": 1},
                "expected_total_rows": 1,
            },
            "source": {"commit": "pin"},
            "controls": {
                "runtime_changes": False, "policy_changes": False,
                "credentials_changed": False, "auto_adoption_enabled": False,
                "main_merge": False, "deployment": False,
            },
        }
        (batch_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        batch = {
            "records": [{
                "capability_id": "ecc:skill:sample", "source_path": "skills/sample/SKILL.md",
                "source_commit": "pin", "source_git_blob_sha": "abc",
                "fetched_blob_sha": "abc", "blob_sha_verified": True,
                "adoption": {"catalogue_state": "RETAINED_OPEN_WORLD", "activation": "DENY_BY_DEFAULT"},
            }]
        }
        (batch_dir / "batch-001.json").write_text(json.dumps(batch), encoding="utf-8")

    def test_valid_single_record_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._fixture(root)
            self.assertEqual(validate(root), [])

    def test_missing_shard_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._fixture(root)
            (root / "catalog/hsar-ecc-review-batches/batch-001.json").unlink()
            self.assertTrue(any("Missing shard" in x for x in validate(root)))

    def test_activation_grant_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._fixture(root)
            path = root / "catalog/hsar-ecc-review-batches/batch-001.json"
            batch = json.loads(path.read_text(encoding="utf-8"))
            batch["records"][0]["adoption"]["activation"] = "ALLOW"
            path.write_text(json.dumps(batch), encoding="utf-8")
            self.assertTrue(any("activation" in x for x in validate(root)))


if __name__ == "__main__":
    unittest.main()
