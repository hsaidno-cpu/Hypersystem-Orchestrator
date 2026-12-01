# HSAR Situational Orchestration Mesh (HSAR-SOM)

**Contract:** 1.1.0-draft  
**Status:** Additive architecture proposal. Existing HSAR v0.3.0 remains authoritative until GOV-01 accepts this proposal and a governed adoption change is approved.

## 1. Capability truth model

The graph separates the capability claim from the evidence that may justify using it. A capability record can only declare CLAIMED. The resolver never trusts a caller-supplied SOURCE_VERIFIED or PERFORMANCE_VALIDATED label.

| State | Meaning | Resolver treatment |
|---|---|---|
| CLAIMED | Self-declared proficiency, no current trusted source attestation | Visible for forensics; excluded from coverage, collaboration, and leadership |
| SOURCE_VERIFIED | Signed and current source snapshot binds canonical repository, package version, commit, path, Git blob SHA and package digest | May satisfy low-risk tasks only when the task policy explicitly permits SOURCE_VERIFIED |
| PERFORMANCE_VALIDATED | Source is verified and signed evaluation runs meet sample/run minimums and the 95% Wilson lower-bound threshold for the task evaluation profile | Default leadership eligibility |
| EXPIRED / UNVERIFIED | Evidence is stale, missing, untrusted, mismatched or invalid | Falls back to CLAIMED; never used for leadership |

The assurance engine derives these states from evidence records. Input graph claims cannot promote themselves.

## 2. Provenance binding

A capability source binding contains:
- Canonical repository identity.
- Published package version.
- Exact source commit SHA.
- Exact source path and Git blob SHA.
- Package/artifact SHA-256 digest.

A source attestation references that exact binding. A new commit, source path, blob, package version or package digest creates a different binding and invalidates old attestations for the changed source. Source identity and observed runtime version are separate facts; this contract records the source version and does not infer a runtime deployment version.

A passing source snapshot is not an invocation receipt. Static inspection, unit tests, integration tests, host invocation and benchmark results remain distinct evidence types.

## 3. Signed evidence and trust keys

Each evidence record is bound to component ID, capability ID, source-binding digest, evidence type, outcome, observation time, expiry, evidence digest and verifier key ID. The current v1 contract uses HMAC-SHA256 attestations. The verifier key map is supplied only through the runtime environment variable HSAR_EVIDENCE_HMAC_KEYS_JSON. Each key declares its allowed evidence types: source-collector keys may sign source snapshots only, while performance-attestor keys may sign evaluation evidence only. The same key cannot certify both the source identity and its performance. Keys must never be committed to the repository, examples, logs or decision receipts.

The signature covers a canonical JSON representation of the evidence payload and its evidence digest. Unknown keys, altered payloads, malformed timestamps, future-dated evidence, expired evidence, unresolved references and source-binding mismatches fail closed.

HMAC is a symmetric trust mechanism: every holder of a verifier key can also mint attestations. Key custody, rotation, separation of duties and restricted access are therefore security-critical. This implementation does not claim public-key non-repudiation or independent third-party identity proof. A later asymmetric-attestation migration may use a public-key trust store and independently verifiable signatures.

## 4. Performance assurance

Performance records must reference the same source binding and declare:
- Evaluation profile, suite and dataset digest.
- Evaluator identity and version.
- Unique run ID.
- Sample count and successful count.
- Observation and expiry timestamps.

Only verified evidence matching the task's declared evaluation profile is comparable. The current policy requires at least two distinct runs, two evaluator identities, two distinct performance-verifier key IDs, ten total samples and a 95% Wilson lower confidence bound of at least 0.60. The resolver uses the lower bound, not a self-reported reliability score or a raw average, so small samples cannot masquerade as certainty.

These are initial conservative policy defaults, not empirically calibrated thresholds. They must be benchmarked against representative historical outcomes before operational adoption. Failed evaluations remain evidence and reduce measured reliability; they are not silently discarded.

## 5. Situational resolver behavior

- Capability coverage is computed only from capabilities that meet the task's minimum assurance state.
- High- and critical-risk tasks always require PERFORMANCE_VALIDATED, even if a task asks for the lower SOURCE_VERIFIED threshold.
- Performance comparisons are scoped to a declared evaluation profile; incomparable workloads are not blended.
- Claimed-only entities remain visible in candidate diagnostics but cannot become team participants or leaders.
- Collaboration edges are generated only between evidence-qualified participants.
- Candidate scores use capability fit, source freshness, performance lower bound, domain fit and availability.
- A previous lead must still be present and evidence-qualified in the current graph before it can be retained during a blocked transfer.

The receipt binds graph, task, assurance-profile and handoff digests. Decision receipts are HMAC-signed by a separate key scoped only to decision_receipt; the signature binds decision ID, receipt digest, key ID and trust state. A missing or invalid signature blocks receipt use for handoff. This authenticates possession of the machine key, not a human identity or GOV-01 approval.

## 6. HSO and governance boundary

This remains an offline, planning-only HSAR component. It does not invoke plugins, grant credentials, create approvals, change HSO routing policy, merge, release, deploy, change rulesets or raise autonomy. It does not write to a WORM ledger. Existing HSO hash-chained JSONL audit is a separate local audit facility; its own contract explicitly identifies hash-chain-only unsigned integrity.

The accepted HSAR v0.3.0 contract and canonical component identities remain untouched. Canonical child repositories remain authoritative for plugin and skill source. HSO owns ecosystem routing; HSAR derives expertise and situational leadership from evidence.

## 7. Operational readiness gaps

Before operational adoption:
1. Build a source collector that reads canonical source repositories at exact commit pins and emits signed source snapshots.
2. Provision verifier keys in a protected runtime secret store, with documented custody, rotation and revocation.
3. Collect reproducible unit, integration, host-invocation and benchmark evidence.
4. Backtest thresholds and ranking against representative workload outcomes, with confidence intervals and adversarial cases.
5. Connect receipts to the existing HSO audit chain and the approved durable/WORM control plane, with independent read-back verification.
6. Perform authorized live-host acceptance. This PR does not invoke hosts or assert live capability.
