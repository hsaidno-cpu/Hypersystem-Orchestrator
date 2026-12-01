# HSAR-SOM evidence-bound implementation and verification record

**Status:** Draft technical implementation. Not an accepted operational capability registry. Keep PR #78 draft; no merge, release, deployment, ruleset change or autonomy increase.

## Acceptance gates

| Gate | Required proof | State |
|---|---|---|
| SOM-E01 | Capability claims are distinct from derived assurance states | Implemented in schema and resolver |
| SOM-E02 | Canonical repository, version, exact commit, path, Git blob and package digest are bound | Contract implemented; live source population not run |
| SOM-E03 | Signed evidence digest and trusted verifier key are checked | HMAC verifier and fail-closed tests implemented |
| SOM-E04 | Evidence freshness, clock skew, expiry and reference integrity are checked | Implemented |
| SOM-E05 | Source-only evidence cannot be represented as performance validation | Implemented |
| SOM-E06 | Repeated performance evidence uses task-scoped evaluation profile and Wilson lower bound | Implemented; thresholds not calibrated against real workload outcomes |
| SOM-E07 | Claims/unverified capabilities are excluded from coverage and leadership | Implemented |
| SOM-E08 | High/critical tasks require PERFORMANCE_VALIDATED | Implemented |
| SOM-E09 | Evidence-qualified participants alone create collaboration edges | Implemented |
| SOM-E10 | Previous leadership is not retained if its current capability evidence is no longer valid | Implemented |
| SOM-E11 | Decision receipt binds graph, task, assurance and handoff digests | Implemented; digest is not an identity signature |
| SOM-E12 | Real source population, independent key custody, durable WORM integration and live-host invocation | NOT_RUN / BLOCKED |

## Runtime key contract

Set HSAR_EVIDENCE_HMAC_KEYS_JSON in the trusted runtime only, as a JSON object mapping key IDs to role-scoped key configurations. Example shape only: {"source-key-id":{"secret":"injected-secret","allowed_evidence_types":["source_snapshot"]},"evaluation-key-id-1":{"secret":"injected-secret","allowed_evidence_types":["benchmark","unit_test","integration_test","host_invocation"]}}. Use separate independently controlled evaluation keys and evaluator identities for each independent evaluation authority. Add a decision-signer key scoped only to decision_receipt; set HSAR_SOM_DECISION_SIGNING_KEY_ID when more than one decision key is trusted. Unsigned receipts are diagnostic only and cannot authorize handoff. Never store real keys in the repository or commit history.

## What passing CI can prove

CI can prove schema behavior, digest/signature implementation against test keys, freshness checks, profile matching, minimum sample/run thresholds, conservative reliability calculations, resolver gating and deterministic replay. CI cannot prove the truth of external source identities, real plugin invocation, secret custody, calibration validity or production WORM durability.

## Required closeout

Record exact base/head SHAs, changed files, exact-head workflow runs, test output and artifact references. Any source claim without a trusted source collector receipt remains CLAIMED. Any capability without enough current evaluation evidence remains SOURCE_VERIFIED or CLAIMED and is not eligible for default leadership.
