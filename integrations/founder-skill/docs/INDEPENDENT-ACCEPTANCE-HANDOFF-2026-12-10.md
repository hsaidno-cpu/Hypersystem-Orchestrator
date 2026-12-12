# Founder Skill — Independent Acceptance Handoff

**Record:** FSK-INDEPENDENT-REVIEW-HANDOFF-2026-12-10  
**Prepared by:** HSO implementation authoring workflow  
**Reviewer:** NOT_ASSIGNED  
**Acceptance state:** `PENDING_INDEPENDENT_REVIEW`

> This is a prepared review packet, not a review result. The authoring workflow must not sign, approve or populate the independent reviewer artifact on the reviewer's behalf.

## 1. Review targets and exact baselines

### WP-02 Reliability & Security

- Upstream: `Jakeschincariol/founder-skill@fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`.
- HSO implementation merged by PR [#107](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/107), merge commit `0d370eebd123fdd86fe5fbcbe64237db6af38a69`.
- Exact tested HSO code head: `f473f7cdaf26bc0de1bb637da4cee70a8d8602b8`.
- CI: [HSO Catalog/Distribution Validation #709](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/47980815226).
- Results: 302/302 HSO tests and 29/29 upstream tests passed on the exact pinned source.

Files to inspect:
- `integrations/founder-skill/adapter.py`
- `integrations/founder-skill/contracts/invocation.schema.json`
- `integrations/founder-skill/contracts/receipt.schema.json`
- `integrations/founder-skill/docs/RELIABILITY-SECURITY-AUDIT.md`
- `tests/test_founder_skill_adapter.py`
- `tests/test_founder_skill_contract_schemas.py`
- `.github/workflows/catalog-validation.yml`

### WP-04 Epistemic & Platform Contract

- HSMART PR [#43](https://github.com/hsaidno-cpu/HSMART/pull/43), head `651eba699da8779a524b06b03d001335229697a6`, base `26bf979401499b503fc33f1dbe3247f495ad5659`.
- Latest Specification Validation: [run #170](https://github.com/hsaidno-cpu/HSMART/actions/runs/47980595809).
- Latest AI Reviewer Evidence: [run #123](https://github.com/hsaidno-cpu/HSMART/actions/runs/47980595775).
- Specification tests: 70 passed, 3 skipped, 1 warning on Ubuntu 24.04, macOS 15 and Windows 2025.
- AI Reviewer Evidence currently fails because `docs/reviews/PR-43-AI-ASSURANCE.json` is absent. The reviewer must create this artifact only after independent review.

Files to inspect:
- `contracts/evidence/founder-skill-evidence.schema.json`
- `contracts/claims/founder-skill-claim.schema.json`
- `docs/integrations/FOUNDER-SKILL-CAPABILITY-INTEGRATION.md`
- `docs/integrations/FOUNDER-SKILL-CANONICAL-CONTRACT-CROSSWALK.md`
- `tests/test_contracts.py`

## 2. WP-02 reviewer questions

1. Verify that the reported upstream defects at Issue #1 are correctly characterized and that the adapter rejects missing costs, malformed financial inputs, ambiguous locale formats, negative/non-finite values and undefined break-even.
2. Inspect whether panel initialization/prompts and subsequent response aggregation truly prevent stale/cross-run answer reuse. Challenge UUID, persona, pitch/customer hash binding, duplicate/missing responses and partial-run handling.
3. Verify pricing respondent provenance and the rule that simulated pricing inputs cannot be relabelled as observed customer evidence.
4. Inspect the business-plan compiler boundary: prove an upstream positive verdict cannot be treated as HSO readiness when required data/panel evidence is missing.
5. Independently reproduce or falsify the upstream public-review prompt-injection concern from Issue #20. Test malicious instructions in review text, nested quoting, Unicode/encoding tricks, URL payloads and generated summaries. Confirm untrusted content cannot alter authority, executor path, environment, approval or tool scope.
6. Review OCI sandbox command construction, path handling, bind mount permissions, environment inheritance, subprocess time/resource/output ceilings, rootless/container runtime posture and image digest binding.
7. Verify HACP approval callback integrity, scope digest completeness, replay/nonce handling, expiry/freshness and CI/head binding. Confirm the adapter fails closed when the trusted verifier is absent.
8. Recompute a reproducible archive/package SHA-256 from the exact upstream commit. Record the archive-generation method, tool/version, source URL, commit SHA, bytes and digest.
9. Assess whether tests are independent enough and whether any meaningful code path is uncovered. The 302/29 results establish CI execution, not comprehensive security proof.

Required output: a signed/traceable reviewer report listing exact files/SHAs inspected, tests performed, observed results, findings/severity, counterevidence, residual risk and a scoped WP-02 disposition. Do not report `SECURITY_VERIFIED` while prompt-injection and host adversarial checks remain untested.

## 3. WP-04 reviewer questions

1. Validate the schema semantics, not just JSON Schema syntax: `SIMULATED` must require zero real customers; `COMPUTED` must carry executor/input/output provenance; observed/experimental evidence must carry collection/experiment provenance.
2. Confirm that independent verification is an assurance state, not an evidence class, and cannot change the evidence origin.
3. Confirm simulation-only claims cannot transition to `PERFORMANCE_VALIDATED`, including through aliases, nested properties or event payloads.
4. Confirm source `source_skill_id`, registry `capability_id`, and execution `action_id` are distinct; test schema negatives for source slug masquerading as registry ID.
5. Review the canonical crosswalk to Capability Manifest, Domain Event Envelope and AI Agent Action Audit Record. Identify missing required fields, digest canonicalization and event lifecycle mappings.
6. Challenge whether the crosswalk is prematurely binding to unregistered event-type vocabulary or illustrative registry IDs. Ensure no fake Universal Capability Registry entries are implied.
7. Verify claim-state lifecycle semantics, independent receipt bindings, stale/revoked transitions and append-only lineage requirements.
8. Check that the HSMART contract does not claim HACP runtime persistence or host invocation that is not implemented.

Required output: exact-head independent review, list of schema and semantic tests, findings, lifecycle/authority concerns, residual gaps and a scoped WP-04 acceptance disposition.

## 4. Acceptance artifact requirements

The HSMART AI Reviewer Evidence workflow expects `docs/reviews/PR-43-AI-ASSURANCE.json`. The assigned reviewer must inspect the exact PR head immediately before review, bind their report to that head SHA and evidence digests, record their own reviewer identity and sign/attest according to the repository's established review contract.

Do not copy a previous reviewer result, fabricate a reviewer identity, reuse a stale head SHA, or let the implementer populate reviewer-owned fields.

Suggested minimum contents (subject to the canonical workflow schema):
- review ID, reviewer principal, review time;
- repository, PR, base SHA and exact reviewed head SHA;
- files/contract versions inspected and source commit;
- review method and tests independently executed;
- finding IDs, severity, epistemic status, evidence references and disposition;
- residual unknowns and explicit non-claims;
- reviewer receipt/signature or accepted attestation.

## 5. Out-of-scope for this review

This review packet does not authorize:
- OCI tenancy signup, billing, cloud resource provisioning or OpenTofu apply;
- Vercel Production deployment, project settings/root-directory changes or secret edits;
- HACP database provisioning/migration or authority cutover;
- credential, permission, repository-ruleset or autonomy changes;
- host activation, semantic invocation or external customer-facing side effects.

WP-06 remains blocked until the named OCI host, immutable image, HACP verifier, canonical Action Ledger, host-native Founder Skill invocation, target read-back and independent runtime acceptance all exist.
