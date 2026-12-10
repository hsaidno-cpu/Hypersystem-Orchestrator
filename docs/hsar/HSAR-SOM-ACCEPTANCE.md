# HSAR-SOM evidence-bound implementation and verification record

**Status:** Merged to HSO main as an offline, planning-only implementation. Not an accepted operational capability registry or operational leadership authority. The source merge does not establish live host invocation, execution permission, approval authority, release acceptance or an autonomy increase. GOV-01 operational adoption remains pending.

The HSO consumption interface is defined in [HACP ↔ HSAR-SOM Integration Contract](../HACP-HSAR-SOM-INTEGRATION.md). This page records source/component acceptance and must not be read as an HSO execution or approval authorization.

## Capability truth model

The graph stores only the assertion state `CAPABILITY_CLAIMED`. The assurance engine derives one of three states from signed evidence:

| State | Proof required | Resolver treatment |
|---|---|---|
| `CAPABILITY_CLAIMED` | Self-declared capability, missing/invalid/stale provenance, unresolved reference, or incomplete assurance | Forensic visibility only; excluded from verified coverage, collaboration eligibility and leadership |
| `CAPABILITY_EVIDENCE_VERIFIED` | Current trusted source attestation bound to canonical repository, package version, exact commit, source path, Git blob SHA and package digest | Counts only when a low-risk task explicitly permits this minimum state |
| `CAPABILITY_PERFORMANCE_VALIDATED` | Evidence-verified source plus current, signed evaluations meeting independent run/evaluator/key, sample-size and Wilson lower-bound policy | Default leadership minimum; mandatory for high/critical tasks |

Caller-supplied assurance labels are not accepted. A dangling, mismatched, duplicate-run or invalid evidence reference taints the entire capability assertion and demotes it to `CAPABILITY_CLAIMED`. A valid record cannot mask a bad reference.

## Acceptance gates

| ID | Acceptance criterion | Implementation evidence | State |
|---|---|---|---|
| SOM-13 | Every capability binds to canonical source and exact version/release/commit | Strict source-binding schema and source attestation comparison are implemented. Canonical full-ecosystem inventory/collection has not run. | **PARTIAL** |
| SOM-14 | Evidence provenance, freshness, signature and reference can be independently verified | Role-scoped HMAC verification, digest checks, expiry/future-time checks and fail-closed reference validation are implemented. External source truth and production key custody are not independently attested. | **PARTIAL** |
| SOM-15 | Unverified capability never counts as verified team coverage | Resolver counts only claims at or above task minimum assurance; invalid/dangling references demote the assertion. Unit tests cover claim-only, signature and source-binding failure paths. | **IMPLEMENTED IN OFFLINE TESTS** |
| SOM-16 | Previous leadership receipt is strict, authentic and verifiable | Strict receipt schema, receipt digest, role-scoped signature, recomputed decision ID, graph/task snapshot digests and HSO audit anchor are checked before transfer. | **IMPLEMENTED IN OFFLINE TESTS** |
| SOM-17 | Leadership transfer is transactional and bound to context/audit integrity | Previous leader must exist in prior and current graph and remain evidence-qualified; each work/risk/decision/artifact/approval reference must resolve to an intact HSO ledger event before new lead is assigned. Failed reconciliation retains the verified previous leader or blocks safely. | **IMPLEMENTED IN OFFLINE TESTS** |
| SOM-18 | Decision receipts are persisted in a durable audit ledger | Receipts are appended to the existing HSO hash-chained JSONL `AuditLog`, with fsync and exact event anchor. The current ledger is local hash-chain storage, not WORM or remote immutable retention. | **LOCAL INTEGRATION; WORM BLOCKED** |
| SOM-19 | Scoring is validated against historical performance | Wilson lower-bound scoring and provisional policy thresholds are implemented. No representative historical backtest, calibration, baseline comparison or outcome study has been completed. | **NOT RUN** |
| SOM-20 | Live invocation provides host-native receipts | No cross-host live invocation has been performed by this PR. No host-native receipts are claimed. | **NOT RUN** |
| SOM-21 | Leadership transfer is tested between distinct components | Offline/synthetic component A → B transfer is covered, including previous receipt, context references and audit anchor. Real host-to-host/component invocation is not tested. | **OFFLINE TEST ONLY** |
| SOM-22 | Full collaboration trace can be reconstructed from audit | HSO decision event includes leader, team, collaboration relationships, coverage and receipt digests; event and chain can be independently verified using the existing verifier. Remote/WORM reconstruction is not proven. | **LOCAL AUDIT TEST ONLY** |

### Existing HSO ledger boundary

HSAR-SOM reuses `tools/hso_super_orchestrator.py::AuditLog`; it does not create a parallel audit database. The ledger verifies event sequence, previous hash and event hash and fsyncs appended events. This provides tamper evidence for the available chain, but it is **not WORM**, does not prove remote retention, and can be rewritten by an actor able to replace the entire file and recompute the chain.

Receipt signatures use role-scoped HMAC-SHA256 keys. HMAC is symmetric: a verifier holding the secret can also mint a signature. It does not provide public-key non-repudiation or establish a human identity. A decision signer must be scoped only to `decision_receipt`; when multiple decision signers are configured, select one explicitly using `HSAR_SOM_DECISION_SIGNING_KEY_ID`. Never commit real secrets.

### What CI can and cannot prove

CI can prove schema enforcement, the deterministic resolver, evidence signature/digest logic against test keys, expiry and reference failures, verified-coverage exclusions, previous receipt checks, context reconciliation, ledger-anchor checks and offline A-to-B transfer behavior.

CI cannot prove live canonical source identity, that an external source collector is honest, secure production key custody, historical scoring calibration, live plugin/skill host invocation, or WORM/remote retention. Synthetic fixture evidence is test material only and is not an attestation about real HSO components.

## Remaining blockers

1. Build and execute the canonical source collector for the current authoritative superhead, orchestrator, plugin, skill and subskill inventory. Every record must include canonical repository, package/release version, exact source commit, source path, Git blob SHA and artifact/package digest. Uncollected claims remain `CAPABILITY_CLAIMED`.
2. Establish independently controlled source and performance attestors, protected key storage, rotation/revocation and asymmetric signing or an explicitly accepted HMAC trust model.
3. Integrate the existing local AuditLog chain with the approved remote durable/WORM retention plane and independent read-back verification. Do not claim WORM until proven.
4. Backtest and calibrate scoring using representative historical task outcomes, independent evaluation datasets, confidence intervals, wrong-leader rates, rework and handoff recovery.
5. Run authorized host-native invocation and cross-component transfer acceptance only after source/evidence gates pass and a separate GOV-01 action scope authorizes it.

## Required closeout

Record exact base/head SHAs, changed files, exact-head workflow runs, test output, artifact references and every uncompleted gate. No operational status may be inferred from a passing unit test. PR #78 is CLOSED / MERGED at merge commit f981111c4571e2925e20fa71875e030c7275f558 (source head eebec49c00986da79ac0fa00946045d3a56fb13e). Operational acceptance remains NOT_ACCEPTED pending current signed source/performance evidence, calibrated representative benchmarks, independent named-host invocation, cross-component handoff tests, and explicit GOV-01 adoption disposition. No execution authorization, approval, permission or autonomy state is changed by the merge.
