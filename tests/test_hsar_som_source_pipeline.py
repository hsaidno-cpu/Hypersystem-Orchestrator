import hashlib
import json
import unittest
from datetime import datetime, timezone

from jsonschema import Draft202012Validator

from tools.hsar_som_assurance import (
    assess_graph, canonical, digest, load_policy, sign_attestation, verify_attestation
)
from tools.hsar_som_ci_performance_attestor import (
    collect_ci_evidence, evaluate_static_package, parse_test_results, summarize_component
)
from tools.hsar_som_source_attestation_collector import (
    collect, collect_one, git_tree_entries, package_tree_digest
)

NOW = datetime(2026, 12, 1, 7, 0, tzinfo=timezone.utc)
REPO = "example-org/source-plugin"
NODE_ID = "R_exampleNode"
COMMIT = "a" * 40
TREE_SHA = "b" * 40
EVALUATION_PROFILE = "source-package-integrity-v1"

KEYS = {
    "hsar-source-collector": {
        "secret": "unit-test-source-secret",
        "allowed_evidence_types": ["source_snapshot"]
    },
    "hsar-static-package-evaluator": {
        "secret": "unit-test-static-secret",
        "allowed_evidence_types": ["package_integrity_test"]
    },
    "hsar-upstream-ci-evaluator": {
        "secret": "unit-test-upstream-ci-secret",
        "allowed_evidence_types": ["unit_test"]
    },
    "hsar-decision-signer": {
        "secret": "unit-test-decision-secret",
        "allowed_evidence_types": ["decision_receipt"]
    }
}

def git_blob_sha(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()

def make_manifest():
    return {
        "schema_version": "1.0.0",
        "manifest_revision": "test-1",
        "description": "test source pin",
        "source_capability_id": "source.package_integrity",
        "source_signing_key_id": "hsar-source-collector",
        "static_evaluator": {
            "evaluator_id": "hsar-static-package-integrity-evaluator",
            "evaluator_version": "1.0.0",
            "suite_id": "static-package-integrity-v1",
            "key_id": "hsar-static-package-evaluator",
            "evaluation_profile": EVALUATION_PROFILE
        },
        "upstream_ci_evaluator": {
            "evaluator_id_prefix": "github-actions-source-ci",
            "evaluator_version": "github-actions-checkrun-v1",
            "key_id": "hsar-upstream-ci-evaluator",
            "evaluation_profile": EVALUATION_PROFILE
        },
        "policy": {
            "source_evidence_ttl_days": 30,
            "performance_evidence_ttl_days": 30,
            "maximum_source_files": 20000,
            "maximum_source_blob_bytes": 1024 * 1024,
            "require_full_tree": True,
            "verify_commit_signature": False
        },
        "sources": [{
            "repository_id": "source-plugin",
            "component_id": "source-plugin",
            "canonical_repository": REPO,
            "repository_node_id": NODE_ID,
            "visibility": "public",
            "pinned_commit": COMMIT,
            "package_version": "1.2.3",
            "package_manifest_path": "plugin.json",
            "package_version_key": "version",
            "readme_path": "README.md",
            "skill_roots": ["skills"],
            "ci_check_names": ["unit-tests"]
        }]
    }

class FakeGitHubAPI:
    def __init__(self, manifest_bytes=None, version="1.2.3", identity=NODE_ID,
                 commit_sha=COMMIT, truncated=False, check_runs=None, logs=None):
        self.manifest_bytes = manifest_bytes or b'{"name":"source-plugin","version":"1.2.3"}\n'
        self.readme_bytes = b"# Source Plugin\n\nTest package.\n"
        self.skill_bytes = b"---\nname: source-skill\ndescription: test\n---\n# Source Skill\n"
        self.version = version
        self.identity = identity
        self.commit_sha = commit_sha
        self.truncated = truncated
        self.check_runs = check_runs or []
        self.logs = logs or ""
        self.blobs = {
            git_blob_sha(self.manifest_bytes): self.manifest_bytes,
            git_blob_sha(self.readme_bytes): self.readme_bytes,
            git_blob_sha(self.skill_bytes): self.skill_bytes
        }
        self.entries = [
            {"path": "plugin.json", "mode": "100644", "type": "blob",
             "sha": git_blob_sha(self.manifest_bytes), "size": len(self.manifest_bytes)},
            {"path": "README.md", "mode": "100644", "type": "blob",
             "sha": git_blob_sha(self.readme_bytes), "size": len(self.readme_bytes)},
            {"path": "skills/source-skill/SKILL.md", "mode": "100644", "type": "blob",
             "sha": git_blob_sha(self.skill_bytes), "size": len(self.skill_bytes)}
        ]
        self.tree_payload = {"tree": self.entries, "truncated": truncated}

    def get_json(self, path):
        if path == f"/repos/{REPO}":
            return {
                "full_name": REPO, "node_id": self.identity, "private": False,
                "archived": False, "disabled": False, "default_branch": "main"
            }
        if path == f"/repos/{REPO}/commits/{COMMIT}":
            return {
                "sha": self.commit_sha,
                "commit": {"tree": {"sha": TREE_SHA}, "verification": {"verified": False}}
            }
        if path == f"/repos/{REPO}/git/trees/{TREE_SHA}?recursive=1":
            return self.tree_payload
        if path == f"/repos/{REPO}/commits/{COMMIT}/check-runs?per_page=100":
            return {"check_runs": self.check_runs}
        raise AssertionError(f"unexpected GitHub API path: {path}")

    def get_contents_file(self, repository, path, ref):
        if repository != REPO or ref != COMMIT:
            raise AssertionError("file retrieval was not pinned to the canonical exact commit")
        if path == "plugin.json":
            return self.manifest_bytes, git_blob_sha(self.manifest_bytes)
        raise AssertionError(f"unexpected contents path: {path}")

    def get_blob(self, repository, blob_sha):
        if repository != REPO or blob_sha not in self.blobs:
            raise AssertionError("unexpected blob request")
        return self.blobs[blob_sha]

    def get_job_logs(self, repository, job_id):
        if repository != REPO or job_id != 1234:
            raise AssertionError("unexpected job log request")
        return self.logs

def collect_source(api=None, manifest=None):
    return collect(
        manifest or make_manifest(),
        api=api or FakeGitHubAPI(),
        trusted_keys=KEYS,
        now=NOW
    )

def valid_check_run(head_sha=COMMIT, conclusion="success"):
    return {
        "id": 1234,
        "name": "unit-tests",
        "head_sha": head_sha,
        "status": "completed",
        "conclusion": conclusion,
        "completed_at": "2026-12-01T06:00:00Z",
        "details_url": "https://github.com/example-org/source-plugin/actions/runs/1",
        "app": {"slug": "github-actions"},
        "check_suite": {"id": 55, "head_sha": head_sha}
    }

class SourceAttestationCollectorTests(unittest.TestCase):
    def test_collects_exact_remote_identity_commit_version_path_blob_and_tree_digest(self):
        api = FakeGitHubAPI()
        receipt = collect_source(api)
        self.assertEqual(receipt["source_attested_count"], 1)
        self.assertEqual(receipt["unverified_count"], 0)
        row = receipt["repositories"][0]
        self.assertEqual(row["status"], "SOURCE_ATTESTED")
        binding = row["source_binding"]
        self.assertEqual(binding["canonical_repository"], f"https://github.com/{REPO}")
        self.assertEqual(binding["repository_node_id"], NODE_ID)
        self.assertEqual(binding["commit_sha"], COMMIT)
        self.assertEqual(binding["package_version"], "1.2.3")
        self.assertEqual(binding["source_path"], "plugin.json")
        self.assertEqual(binding["blob_sha"], git_blob_sha(api.manifest_bytes))
        self.assertEqual(
            binding["package_digest"],
            package_tree_digest(git_tree_entries(api.tree_payload, 20000))
        )
        self.assertEqual(binding["package_digest_algorithm"], "HSAR-GIT-TREE-SHA256-V1")
        valid, reason = verify_attestation(
            row["evidence_record"], KEYS, NOW, load_policy()
        )
        self.assertTrue(valid, reason)

    def test_wrong_remote_node_id_is_unverified(self):
        receipt = collect_source(FakeGitHubAPI(identity="R_wrongNode"))
        self.assertEqual(receipt["source_attested_count"], 0)
        self.assertEqual(receipt["repositories"][0]["status"], "UNVERIFIED")
        self.assertEqual(receipt["repositories"][0]["failure_code"], "REMOTE_REPOSITORY_NODE_ID_MISMATCH")

    def test_wrong_exact_commit_is_unverified(self):
        receipt = collect_source(FakeGitHubAPI(commit_sha="c" * 40))
        self.assertEqual(receipt["repositories"][0]["status"], "UNVERIFIED")
        self.assertEqual(receipt["repositories"][0]["failure_code"], "REMOTE_EXACT_COMMIT_MISMATCH")

    def test_wrong_package_version_is_unverified(self):
        api = FakeGitHubAPI(manifest_bytes=b'{"name":"source-plugin","version":"9.9.9"}\n')
        receipt = collect_source(api)
        self.assertEqual(receipt["repositories"][0]["status"], "UNVERIFIED")
        self.assertEqual(receipt["repositories"][0]["failure_code"], "PACKAGE_VERSION_MISMATCH")

    def test_truncated_git_tree_is_unverified(self):
        receipt = collect_source(FakeGitHubAPI(truncated=True))
        self.assertEqual(receipt["repositories"][0]["status"], "UNVERIFIED")
        self.assertEqual(receipt["repositories"][0]["failure_code"], "REMOTE_TREE_TRUNCATED")

    def test_manifest_blob_mismatch_is_unverified(self):
        class TamperedContentsAPI(FakeGitHubAPI):
            def get_contents_file(self, repository, path, ref):
                raw, _ = super().get_contents_file(repository, path, ref)
                return raw, "0" * 40
        receipt = collect_source(TamperedContentsAPI())
        self.assertEqual(receipt["repositories"][0]["failure_code"], "PACKAGE_MANIFEST_BLOB_SHA_MISMATCH")

    def test_source_signing_key_must_be_source_snapshot_scoped(self):
        manifest = make_manifest()
        manifest["source_signing_key_id"] = "hsar-static-package-evaluator"
        receipt = collect_source(FakeGitHubAPI(), manifest)
        self.assertEqual(receipt["repositories"][0]["status"], "UNVERIFIED")

class IndependentPerformanceAttestorTests(unittest.TestCase):
    def test_unittest_parser_excludes_skipped_tests_from_sample_denominator(self):
        parsed = parse_test_results("Ran 10 tests in 0.01s\n\nOK (skipped=2)\n", "success")
        self.assertEqual(parsed["sample_size"], 8)
        self.assertEqual(parsed["success_count"], 8)
        self.assertEqual(parsed["outcome"], "PASS")

    def test_failed_unittest_run_is_attested_as_failure(self):
        parsed = parse_test_results(
            "Ran 10 tests in 0.01s\n\nFAILED (failures=1)\n", "failure"
        )
        self.assertEqual(parsed["sample_size"], 10)
        self.assertEqual(parsed["success_count"], 9)
        self.assertEqual(parsed["outcome"], "FAIL")

    def test_missing_test_summary_produces_no_performance_attestation(self):
        parsed = parse_test_results("Build completed; no test report emitted.", "success")
        self.assertIsNone(parsed)

    def test_static_package_checks_and_exact_sha_ci_produce_two_signed_evidence_records(self):
        manifest = make_manifest()
        api = FakeGitHubAPI(
            check_runs=[valid_check_run()],
            logs="Ran 10 tests in 0.02s\n\nOK\n"
        )
        source_receipt = collect_source(api, manifest)
        source = source_receipt["repositories"][0]
        self.assertEqual(source["status"], "SOURCE_ATTESTED")

        static_record, static_result = evaluate_static_package(
            api, manifest["sources"][0], source, manifest, KEYS, NOW
        )
        self.assertEqual(static_result.get("status"), "EVALUATED", static_result)
        self.assertEqual(static_result["outcome"], "PASS")
        self.assertEqual(static_result["sample_size"], 8)
        self.assertEqual(static_record["evidence_type"], "package_integrity_test")

        ci_records, ci_results = collect_ci_evidence(
            api, manifest["sources"][0], source, manifest, KEYS, NOW
        )
        self.assertEqual(len(ci_records), 1)
        self.assertEqual(ci_results[0]["outcome"], "PASS")
        self.assertEqual(ci_records[0]["evaluation"]["sample_size"], 10)

        all_performance = [static_record, *ci_records]
        summary = summarize_component("source-plugin", True, all_performance, load_policy())
        self.assertEqual(summary["assurance_projection"], "CAPABILITY_PERFORMANCE_VALIDATED")
        self.assertEqual(summary["evaluator_count"], 2)
        self.assertEqual(summary["evaluator_key_count"], 2)
        self.assertEqual(summary["sample_count"], 18)

        source_record = source["evidence_record"]
        graph = {
            "schema_version": "1.1.0",
            "graph_revision": "test-source-package-integrity",
            "components": [{
                "component_id": "source-plugin",
                "display_name": "Source Plugin",
                "entity_type": "plugin",
                "status": "active",
                "availability": "available",
                "domain_tags": ["source-integrity"],
                "supported_roles": [],
                "capabilities": [{
                    "capability_id": "source.package_integrity",
                    "proficiency": 5,
                    "claim_state": "CAPABILITY_CLAIMED",
                    "source_binding": source["source_binding"],
                    "evidence_refs": [
                        source_record["evidence_id"],
                        static_record["evidence_id"],
                        ci_records[0]["evidence_id"]
                    ]
                }]
            }],
            "edges": [],
            "evidence_records": [source_record, static_record, *ci_records]
        }
        profile = assess_graph(graph, EVALUATION_PROFILE, trusted_keys=KEYS, now=NOW)["profiles"][0]
        self.assertEqual(profile["assurance_state"], "CAPABILITY_PERFORMANCE_VALIDATED")
        self.assertEqual(profile["source_repository"], f"https://github.com/{REPO}")
        self.assertEqual(profile["source_commit_sha"], COMMIT)

    def test_ci_from_different_commit_is_not_attested(self):
        manifest = make_manifest()
        api = FakeGitHubAPI(check_runs=[valid_check_run(head_sha="d" * 40)], logs="Ran 10 tests in 0.01s\n\nOK\n")
        source = collect_source(api, manifest)["repositories"][0]
        records, results = collect_ci_evidence(api, manifest["sources"][0], source, manifest, KEYS, NOW)
        self.assertEqual(records, [])
        self.assertEqual(results[0]["status"], "NO_EXACT_SHA_CHECK_RUN")

    def test_successful_check_without_parseable_test_count_is_not_performance_evidence(self):
        manifest = make_manifest()
        api = FakeGitHubAPI(check_runs=[valid_check_run()], logs="Build passed. No tests were executed.")
        source = collect_source(api, manifest)["repositories"][0]
        records, results = collect_ci_evidence(api, manifest["sources"][0], source, manifest, KEYS, NOW)
        self.assertEqual(records, [])
        self.assertEqual(results[0]["status"], "NO_PARSABLE_TEST_SUMMARY")

    def test_source_integrity_evidence_does_not_promote_arbitrary_functional_capability(self):
        manifest = make_manifest()
        api = FakeGitHubAPI(check_runs=[valid_check_run()], logs="Ran 10 tests in 0.02s\n\nOK\n")
        source = collect_source(api, manifest)["repositories"][0]
        static_record, _ = evaluate_static_package(api, manifest["sources"][0], source, manifest, KEYS, NOW)
        ci_records, _ = collect_ci_evidence(api, manifest["sources"][0], source, manifest, KEYS, NOW)
        source_record = source["evidence_record"]
        graph = {
            "schema_version": "1.1.0", "graph_revision": "functional-claim-only",
            "components": [{
                "component_id": "source-plugin", "display_name": "Source Plugin",
                "entity_type": "plugin", "status": "active", "availability": "available",
                "domain_tags": [], "supported_roles": [],
                "capabilities": [{
                    "capability_id": "independent_market_analysis",
                    "proficiency": 5, "claim_state": "CAPABILITY_CLAIMED",
                    "source_binding": source["source_binding"],
                    "evidence_refs": [source_record["evidence_id"], static_record["evidence_id"],
                                      ci_records[0]["evidence_id"]]
                }]
            }],
            "edges": [], "evidence_records": [source_record, static_record, *ci_records]
        }
        profile = assess_graph(graph, EVALUATION_PROFILE, trusted_keys=KEYS, now=NOW)["profiles"][0]
        self.assertEqual(profile["assurance_state"], "CAPABILITY_CLAIMED")

if __name__ == "__main__":
    unittest.main()
