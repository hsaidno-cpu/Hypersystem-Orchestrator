import hashlib
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

from tools.hsar_external_knowledge_pipeline import (
    GENESIS,
    PipelineError,
    audit_chain,
    build_mappings,
    check_execution_registry,
    git_blob_sha,
    make_receipt,
    normalize_url,
    parse_readme,
    quality_report,
    validate_manifest,
    verify_audit,
)
from tools.hsar_som_assurance import verify_attestation

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "catalog/hsar-external-knowledge-source-manifest.json").read_text())
MAPPING = json.loads((ROOT / "catalog/hsar-external-knowledge-capability-mapping.json").read_text())
PLUGINS = json.loads((ROOT / "catalog/plugins.json").read_text())
EXECUTION = json.loads((ROOT / "catalog/hsar-external-knowledge-execution-registry.json").read_text())
FIXTURE = (ROOT / "tests/fixtures/tbsk-readme-fixture.md").read_text()
NOW = datetime(2026, 12, 5, 0, 0, tzinfo=timezone.utc)


class ExternalKnowledgePipelineTests(unittest.TestCase):
    def test_manifest_has_all_fifteen_categories_and_exact_pins(self):
        validate_manifest(MANIFEST)
        self.assertEqual(len(MANIFEST["chapter_categories"]), 15)
        self.assertEqual(len(MANIFEST["pinned_commit"]), 40)

    def test_git_blob_sha_uses_git_object_header(self):
        content = b"fixture\n"
        self.assertEqual(len(git_blob_sha(content)), 40)
        self.assertNotEqual(git_blob_sha(content), hashlib.sha1(content).hexdigest())

    def test_parser_covers_all_fifteen_categories_in_fixture(self):
        resources = parse_readme(FIXTURE, MANIFEST)
        categories = {row["category"] for row in resources}
        self.assertEqual(categories, set(MANIFEST["chapter_categories"]))
        self.assertGreaterEqual(len(resources), 15)

    def test_each_resource_has_line_provenance_and_execution_denied(self):
        for row in parse_readme(FIXTURE, MANIFEST):
            self.assertEqual(row["source_ref"]["repository"], MANIFEST["canonical_repository"])
            self.assertEqual(row["source_ref"]["commit"], MANIFEST["pinned_commit"])
            self.assertGreaterEqual(row["source_ref"]["line_start"], 1)
            self.assertEqual(row["execution_eligibility"], "DENIED")
            self.assertTrue(row["execution_blockers"])

    def test_shell_recipe_does_not_embed_command_body(self):
        resources = parse_readme(FIXTURE, MANIFEST)
        recipe = next(row for row in resources if row["title"] == "Print current directory")
        self.assertEqual(recipe["record_type"], "shell_recipe")
        self.assertEqual(recipe["code_block_count"], 1)
        self.assertFalse(recipe["code_text_embedded"])
        self.assertNotIn("pwd", json.dumps(recipe))

    def test_shell_function_is_classified(self):
        resources = parse_readme(FIXTURE, MANIFEST)
        function = next(row for row in resources if row["title"] == "Domain resolve")
        self.assertEqual(function["record_type"], "shell_function")
        self.assertEqual(function["code_block_count"], 1)

    def test_security_references_require_dual_use_review(self):
        resources = parse_readme(FIXTURE, MANIFEST)
        security = next(row for row in resources if row["category"] == "Hacking/Penetration Testing")
        self.assertEqual(security["risk_class"], "DUAL_USE_SECURITY_REVIEW_REQUIRED")

    def test_duplicate_urls_are_reported_without_dropping_rows(self):
        resources = parse_readme(FIXTURE, MANIFEST)
        resources.append(dict(resources[0], resource_id="duplicate-fixture-row"))
        report = quality_report(resources, {"commit_author_date": None}, MANIFEST, NOW)
        self.assertGreaterEqual(report["duplicate_url_group_count"], 1)
        self.assertEqual(report["resource_count"], len(resources))

    def test_old_source_snapshot_is_reported_stale(self):
        report = quality_report(
            parse_readme(FIXTURE, MANIFEST),
            {"commit_author_date": "2024-11-19T14:00:34Z"}, MANIFEST, NOW,
        )
        self.assertEqual(report["source_snapshot_freshness"], "STALE_SNAPSHOT")
        self.assertEqual(report["link_validation_status"], "NOT_RUN")

    def test_url_normalization_removes_fragment_and_default_port(self):
        self.assertEqual(
            normalize_url("HTTPS://Example.COM:443/path#section"),
            "https://example.com/path",
        )

    def test_empty_execution_registry_passes_but_never_grants(self):
        result = check_execution_registry(EXECUTION, {"resource-1"})
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["execution_registry_empty"])
        self.assertFalse(result["execution_allowed_by_pipeline"])

    def test_non_empty_execution_registry_fails_closed(self):
        bad = {
            "admission_policy": {"default_decision": "DENY", "automatic_promotion": False},
            "entries": [{"resource_id": "resource-1"}],
        }
        with self.assertRaisesRegex(PipelineError, "EXECUTION_REGISTRY_NON_EMPTY"):
            check_execution_registry(bad, {"resource-1"})

    def test_mapping_rejects_unknown_plugin_keys(self):
        bad = {"mappings": [{
            "mapping_id": "bad", "capability_domain": "test",
            "related_hso_plugin_keys": ["made-up-plugin"],
            "source_categories": [], "title_keywords": [],
        }]}
        with self.assertRaisesRegex(PipelineError, "CAPABILITY_MAPPING_UNKNOWN_PLUGIN_KEYS"):
            build_mappings(bad, [], PLUGINS)

    def test_mapping_is_candidate_only_not_invocation(self):
        rows = build_mappings(MAPPING, parse_readme(FIXTURE, MANIFEST), PLUGINS)
        self.assertGreaterEqual(len(rows), 6)
        self.assertTrue(all(row["mapping_status"] == "PROPOSED_CANDIDATE_MAPPING" for row in rows))
        self.assertTrue(all(row["invocation_state"] == "NOT_VERIFIED" for row in rows))
        self.assertTrue(all(row["execution_authorized"] is False for row in rows))

    def test_hso_hmac_receipt_is_signed_with_role_scoped_source_key(self):
        keys = {
            "hsar-source-collector": {
                "secret": "unit-test-secret-only",
                "allowed_evidence_types": ["source_snapshot"],
            }
        }
        payload = {
            "receipt_type": "TEST_RECEIPT",
            "source_digest_sha256": "a" * 64,
            "evidence_outcome": "PASS",
        }
        result = make_receipt(payload, MANIFEST, keys, NOW, "TEST")
        self.assertEqual(result["signature_status"], "SIGNED_HMAC_SHA256")
        self.assertEqual(result["evidence_authenticity"], "HSO_ROLE_SCOPED_ATTESTATION")
        self.assertIsNotNone(result["evidence_record"]["signature"])
        policy = {"maximum_future_clock_skew_seconds": 120}
        valid, reason = verify_attestation(result["evidence_record"], keys, NOW, policy)
        self.assertTrue(valid, reason)

    def test_receipt_without_signing_key_is_explicitly_unsigned(self):
        payload = {
            "receipt_type": "TEST_RECEIPT",
            "source_digest_sha256": "b" * 64,
            "evidence_outcome": "PARTIAL",
        }
        result = make_receipt(payload, MANIFEST, {}, NOW, "TEST")
        self.assertEqual(result["signature_status"], "NOT_SIGNED_TRUSTED_KEY_UNAVAILABLE")
        self.assertEqual(result["evidence_authenticity"], "CONTENT_INTEGRITY_ONLY")
        self.assertIsNone(result["evidence_record"])

    def test_audit_chain_verifies_and_detects_tampering(self):
        events = audit_chain(
            [{"event_type": "INGESTION_STARTED", "stage": "G1"},
             {"event_type": "EXTRACTION_COMPLETED", "stage": "G2"}],
            NOW, "fixture-run",
        )
        self.assertEqual(events[0]["previous_event_hash"], GENESIS)
        valid, reason = verify_audit(events)
        self.assertTrue(valid, reason)
        changed = [dict(row) for row in events]
        changed[0]["event_type"] = "ALTERED"
        valid, reason = verify_audit(changed)
        self.assertFalse(valid)
        self.assertEqual(reason, "AUDIT_EVENT_HASH_MISMATCH")

    def test_audit_chain_rejects_sequence_gap(self):
        events = audit_chain([{"event_type": "ONE", "stage": "G1"}], NOW, "fixture-run")
        events[0]["sequence"] = 2
        valid, reason = verify_audit(events)
        self.assertFalse(valid)
        self.assertEqual(reason, "AUDIT_SEQUENCE_OR_PREVIOUS_HASH_INVALID")


if __name__ == "__main__":
    unittest.main()
