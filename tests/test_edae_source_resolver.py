import unittest

from tools.edae_source_resolver import ResolutionRequest, resolve_source


ACCEPTED = "a" * 40
HEAD = "b" * 40
NOW = "2026-12-27T10:00:00Z"


def request(**overrides):
    values = {
        "provider": "github",
        "repository_id": "1467501661",
        "resolved_repository_id": "1467501661",
        "owner_id": "252522977",
        "resolved_owner_id": "252522977",
        "repository_full_name": "hsaidno-cpu/Hypersystem-Orchestrator",
        "authorized_branch": "main",
        "resolved_branch": "main",
        "resolved_head_sha": HEAD,
        "accepted_source_sha": ACCEPTED,
        "authorization_context_ref": "authctx:fixture:read-only",
        "source_event_id": "evt-001",
        "observed_at": NOW,
        "recorded_at": "2026-12-27T10:00:01Z",
        "identity_verified": True,
        "authorization_valid": True,
        "branch_available": True,
        "ancestry_relation": "FAST_FORWARD",
    }
    values.update(overrides)
    return ResolutionRequest(**values)


class SourceResolutionTests(unittest.TestCase):
    def test_fast_forward_is_source_changed(self):
        result = resolve_source(request())
        self.assertEqual(result["assessment_status"], "SOURCE_CHANGED")
        self.assertEqual(result["resolution_outcome"], "FAST_FORWARD")
        self.assertEqual(len(result["evidence_digest"]), 64)

    def test_unchanged_source_is_current(self):
        result = resolve_source(request(resolved_head_sha=ACCEPTED, ancestry_relation="SAME"))
        self.assertEqual(result["assessment_status"], "SOURCE_CURRENT")

    def test_receipt_is_deterministic(self):
        self.assertEqual(resolve_source(request()), resolve_source(request()))

    def test_repository_id_mismatch_fails_closed(self):
        result = resolve_source(request(resolved_repository_id="another-repo-id"))
        self.assertEqual(result["reason_code"], "IDENTITY_MISMATCH")
        self.assertEqual(result["assessment_status"], "UNREADABLE")

    def test_missing_resolved_repository_id_fails_closed(self):
        result = resolve_source(request(resolved_repository_id=None))
        self.assertEqual(result["reason_code"], "RESOLVED_REPOSITORY_ID_MISSING")

    def test_owner_id_change_requires_revalidation(self):
        result = resolve_source(request(resolved_owner_id="new-owner-id"))
        self.assertEqual(result["assessment_status"], "IDENTITY_REVALIDATION_REQUIRED")

    def test_missing_resolved_owner_id_fails_closed(self):
        result = resolve_source(request(resolved_owner_id=None))
        self.assertEqual(result["reason_code"], "RESOLVED_OWNER_ID_MISSING")

    def test_provider_identity_unverified_fails_closed(self):
        result = resolve_source(request(identity_verified=False))
        self.assertEqual(result["reason_code"], "PROVIDER_IDENTITY_UNVERIFIED")

    def test_unauthorized_source_fails_closed(self):
        self.assertEqual(resolve_source(request(authorization_valid=False))["assessment_status"], "AUTH_BLOCKED")

    def test_unauthorized_branch_fails_closed(self):
        self.assertEqual(resolve_source(request(resolved_branch="release"))["reason_code"], "UNAUTHORIZED_BRANCH")

    def test_owner_transfer_requires_revalidation(self):
        self.assertEqual(resolve_source(request(owner_transfer_detected=True))["assessment_status"], "IDENTITY_REVALIDATION_REQUIRED")

    def test_unavailable_branch_fails_closed(self):
        self.assertEqual(resolve_source(request(branch_available=False))["assessment_status"], "BRANCH_UNAVAILABLE")

    def test_missing_head_sha_fails_closed(self):
        self.assertEqual(resolve_source(request(resolved_head_sha=None))["reason_code"], "INVALID_OR_MISSING_HEAD_SHA")

    def test_invalid_sha_format_fails_closed(self):
        self.assertEqual(resolve_source(request(resolved_head_sha="not-a-sha"))["assessment_status"], "RESOLUTION_DEFERRED")

    def test_non_fast_forward_is_not_accepted_as_current(self):
        result = resolve_source(request(ancestry_relation="NON_FAST_FORWARD"))
        self.assertEqual(result["assessment_status"], "HISTORY_DIVERGENCE")
        self.assertEqual(result["resolution_outcome"], "NON_FAST_FORWARD")

    def test_diverged_history_is_held(self):
        self.assertEqual(resolve_source(request(ancestry_relation="DIVERGED"))["assessment_status"], "HISTORY_DIVERGENCE")

    def test_unverifiable_history_is_held(self):
        self.assertEqual(resolve_source(request(ancestry_relation="UNKNOWN"))["resolution_outcome"], "HISTORY_UNVERIFIABLE")

    def test_ref_rewrite_requires_provider_event_reference(self):
        result = resolve_source(request(ancestry_relation="DIVERGED", provider_ref_rewrite_event_ref="github-audit:event-77"))
        self.assertEqual(result["resolution_outcome"], "REF_REWRITE_SUSPECTED")

    def test_ancestry_alone_does_not_claim_ref_rewrite(self):
        self.assertNotEqual(resolve_source(request(ancestry_relation="DIVERGED"))["resolution_outcome"], "REF_REWRITE_SUSPECTED")

    def test_duplicate_source_event_is_deferred(self):
        result = resolve_source(request(previous_observation={"source_event_id": "evt-001", "observed_at": "2026-12-27T09:59:00Z"}))
        self.assertEqual(result["reason_code"], "DUPLICATE_SOURCE_EVENT")

    def test_out_of_order_source_event_is_deferred(self):
        result = resolve_source(request(source_event_id="evt-002", observed_at="2026-12-27T09:58:00Z", previous_observation={"source_event_id": "evt-001", "observed_at": "2026-12-27T09:59:00Z"}))
        self.assertEqual(result["reason_code"], "OUT_OF_ORDER_SOURCE_EVENT")

    def test_timezone_is_required(self):
        with self.assertRaises(ValueError):
            resolve_source(request(observed_at="2026-12-27T10:00:00"))

    def test_ancestry_sha_contradiction_is_unverifiable(self):
        result = resolve_source(request(resolved_head_sha=HEAD, accepted_source_sha=ACCEPTED, ancestry_relation="SAME"))
        self.assertEqual(result["resolution_outcome"], "HISTORY_UNVERIFIABLE")


if __name__ == "__main__":
    unittest.main()
