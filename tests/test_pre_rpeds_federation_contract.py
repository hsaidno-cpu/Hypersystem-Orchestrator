import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PreFederationStaticContractTests(unittest.TestCase):
    def test_target_selector_is_used_in_every_multi_host_flow(self):
        edge = (ROOT / "supabase/functions/pre-core-federation/index.ts").read_text()
        contract = (ROOT / "supabase/functions/pre-core-federation/contract.ts").read_text()
        self.assertGreaterEqual(len(re.findall(r"selectReleaseTargetHosts(?:<any>)?\\(", edge)), 3)
        self.assertRegex(edge, r"selectTargetedReleases(?:<any>)?\\(releases \\?\\? \\[\\], host, hostId, true\\)")
        self.assertIn("hostReleaseAccessStatus(hostAuth, hostId, true, releaseTargets)", edge)
        self.assertIn("isReleaseTarget(targetHostIds, hostId)", contract)
        self.assertIn("parseTargetHostIds(e.target_host_ids)", edge)

    def test_package_acceptance_and_runtime_verification_are_separate(self):
        edge = (ROOT / "supabase/functions/pre-core-federation/index.ts").read_text()
        contract = (ROOT / "supabase/functions/pre-core-federation/contract.ts").read_text()
        self.assertIn('"PACKAGE_ACCEPTED"', edge)
        self.assertIn('hasPackageAcceptanceEvidence(body)', edge)
        self.assertIn('hasLiveRuntimeEvidence(body)', edge)
        self.assertIn('verification_scope: state === "VERIFIED" ? "LIVE_HOST_RUNTIME" : state === "PACKAGE_ACCEPTED" ? "PACKAGE_CI" : "HELD"', edge)
        self.assertIn('test.scope === "PACKAGE_CI"', contract)
        self.assertIn('test.scope === "LIVE_HOST_RUNTIME"', contract)

    def test_database_migration_enforces_state_evidence_contract(self):
        migration_path = ROOT / "supabase/migrations/20261128210000_pre_rpeds_package_runtime_acceptance_v2.sql"
        migration = migration_path.read_text()
        self.assertIn("'PACKAGE_ACCEPTED'", migration)
        self.assertIn("runtime_invocation_ref", migration)
        self.assertIn("verification_scope = 'LIVE_HOST_RUNTIME'", migration)
        self.assertIn("deployment_ref ~ '^https://", migration)
        self.assertIn("runtime_invocation_ref ~ '^https://", migration)
        self.assertIn('"scope":"LIVE_HOST_RUNTIME","status":"PASS"', migration)
        self.assertIn("pre_host_adoption_receipt_classifications", migration)
        self.assertIn("classification_state", migration)
        self.assertIn("trusted_run_attestation_matches", migration)
        self.assertIn("original_test_results jsonb not null", migration)
        self.assertIn("original_receipt_payload jsonb not null", migration)
        self.assertIn("a.repository_id = 1464069866", migration)
        self.assertIn("a.workflow_path = '.github/workflows/pre-rpeds-host-adopt.yml'", migration)
        self.assertIn("a.head_sha = split_part(coalesce(r.commit_ref,''), '/commit/', 2)", migration)


    def test_legacy_receipts_are_downgraded_not_promoted(self):
        migration = (ROOT / "supabase/migrations/20261128210000_pre_rpeds_package_runtime_acceptance_v2.sql").read_text()
        self.assertIn("where r.adoption_state = 'VERIFIED'", migration)
        self.assertIn("when legacy.deployment_ref is not null then 'HELD'", migration)
        self.assertIn("when not coalesce(legacy.trusted_run_attestation_matches,false) then 'HELD'", migration)
        self.assertIn("else 'PACKAGE_ACCEPTED'", migration)
        self.assertIn("current_kernel_version = null", migration)
        self.assertIn("current_release_id = null", migration)
        self.assertIn("last_adopted_at = null", migration)

    def test_hso_reconciler_uses_short_lived_oidc_not_shared_secret(self):
        workflow = (ROOT / ".github/workflows/pre-rpeds-federation.yml").read_text()
        scheduled = workflow.split("  scheduled-reconciliation:", 1)[1]
        client = (ROOT / "tools/pre_rpeds_federation_sync.py").read_text()
        edge = (ROOT / "supabase/functions/pre-core-federation/index.ts").read_text()
        self.assertIn("id-token: write", scheduled)
        self.assertIn("ref: main", scheduled)
        self.assertIn("persist-credentials: false", scheduled)
        self.assertIn("python tools/pre_rpeds_federation_sync.py reconcile", scheduled)
        self.assertIn("PRE_FEDERATION_RECONCILIATION_ENABLED", scheduled)
        self.assertNotIn("HSO_SYNC_TOKEN", scheduled)
        self.assertNotIn("PRE_FEDERATION_URL", scheduled)
        self.assertIn("request_oidc_token(base_url)", client)
        self.assertIn("post_oidc(endpoint, oidc_token, payload)", client)
        self.assertIn('"schedule", "workflow_dispatch"', edge)
        self.assertGreaterEqual(edge.count('String(claims.repository_owner_id ?? "") === "252522977"'), 4)


    def test_target_isolation_and_disabled_host_are_wired_into_routes(self):
        edge = (ROOT / "supabase/functions/pre-core-federation/index.ts").read_text()
        self.assertRegex(edge, r"selectTargetedReleases(?:<any>)?\\(releases \\?\\? \\[\\], host, hostId, true\\)")
        self.assertIn("hostReleaseAccessStatus(hostAuth, hostId, true, releaseTargets)", edge)
        self.assertIn("host.enabled !== true", edge)
        self.assertIn("hostAuth.enabled !== true", edge)

    def test_reconciliation_rejects_missing_or_disabled_declared_targets(self):
        edge = (ROOT / "supabase/functions/pre-core-federation/index.ts").read_text()
        reconcile = edge.split('if (req.method === "POST" && path === "reconcile")', 1)[1]
        self.assertIn("targetHosts.length !== releaseTargets.length", reconcile)
        self.assertIn("targetHost.enabled !== true", reconcile)
        self.assertIn("SKIPPED_TARGET_HOST_MISSING_OR_DISABLED", reconcile)

    def test_migration_preserves_historical_tests_and_adds_independent_provenance(self):
        migration = (ROOT / "supabase/migrations/20261128210000_pre_rpeds_package_runtime_acceptance_v2.sql").read_text()
        self.assertIn("original_test_results jsonb not null", migration)
        self.assertIn("original_receipt_payload jsonb not null", migration)
        self.assertIn("pre_host_ci_run_attestations", migration)
        self.assertIn("pre_enforce_host_adoption_evidence_contract", migration)
        self.assertNotIn("test_results = case", migration)

    def test_preflight_is_read_only_and_checks_canonical_readback(self):
        preflight = (ROOT / "supabase/diagnostics/pre_rpeds_package_runtime_acceptance_preflight.sql").read_text()
        self.assertIn("readback_version_matches", preflight)
        self.assertIn("readback_digest_matches", preflight)
        self.assertIn("trusted_run_attestation_matches", preflight)
        self.assertNotIn("UPDATE ", preflight.upper())
        self.assertNotIn("ALTER TABLE", preflight.upper())

if __name__ == "__main__":
    unittest.main()
