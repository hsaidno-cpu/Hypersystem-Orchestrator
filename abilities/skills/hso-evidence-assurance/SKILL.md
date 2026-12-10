---
name: hso-evidence-assurance
description: Evaluate HSMART–HSO claims against exact source, artifact, CI, host and runtime evidence. Preserve NOT_RUN and partial states whenever proof is missing.
version: 0.1.0
---

# HSO Evidence Assurance

Determine whether an HSMART–HSO capability claim is supported by evidence at the level being claimed. A catalogue entry, document, passing test or agent statement is not sufficient by itself.

## Evidence classes

Use the current canonical project taxonomy. At minimum, distinguish:
- **E1 — Source:** canonical repository, exact full commit SHA, source paths, manifests, dependencies, licenses and provenance.
- **E2 — Evaluation:** test/evaluation contract, evaluator identity/version, inputs, expected outcomes, findings and exact run.
- **E3 — Integration:** pinned adapter/package, producer-consumer compatibility, contract tests, package digest and source-to-artifact lineage.
- **E4 — Verification:** exact-head CI, independent negative tests, checksums/signatures, host activation receipts and read-back.
- **E5 — Operational:** named environment/runtime, deployment identity, access policy, observability, failure recovery, rollback and operational receipts.

A source manifest can establish E1. A unit test can support a narrow E2 claim. Neither proves E4 host activation or E5 operational readiness.

## Verification procedure

1. Translate each statement into a falsifiable claim.
2. Identify its authoritative producer and source of truth.
3. Obtain exact source commit, artifact SHA-256, manifest version and dependency lock.
4. Verify the chain: source pin -> build/run identity -> artifact digest -> CI/evaluation receipt -> host/runtime receipt.
5. Confirm every receipt targets the exact commit/artifact under review.
6. Check freshness, signature status, provenance, permission scope and whether the source changed after testing.
7. Inspect negative tests: unauthorized access denied, wrong SHA rejected, stale approval rejected, scope expansion rejected, replayed nonce rejected, and missing evidence remains unverified.
8. Read back the stored report or artifact and recompute its digest when possible.
9. Record unavailable checks as NOT_RUN; partial evidence as PARTIAL; broken prerequisites as BLOCKED.

## Status rules

- DOCUMENTED != IMPLEMENTED.
- IMPLEMENTED != TESTED.
- TESTED != VERIFIED.
- CI PASS != HOST_VERIFIED.
- HOST_VERIFIED != PERFORMANCE_VALIDATED.
- Publisher-declared digest != independently recomputed digest.
- Source-derived SBOM != binary SBOM.
- Mocked call != live external integration.
- A model-generated report != independent review unless the reviewer is actually isolated and separately provisioned.

## Governance boundary

Do not create or imply GOV-01 approval. Do not approve, merge, deploy, change rulesets, provision secrets or elevate autonomy. Protected operations require an exact-scope HACP action/permit and a verifiable final receipt.

## Required assurance report

For each claim, provide its exact wording, source authority/full SHA, artifact/version/digest, test/evaluator and run URL, host/runtime name/version if applicable, positive and negative test results, status/reason, freshness/expiry, limitations and missing evidence.

If the target host is not accessible, state HOST_ACTIVATION_NOT_RUN. Never invent a receipt to make the status appear complete.
