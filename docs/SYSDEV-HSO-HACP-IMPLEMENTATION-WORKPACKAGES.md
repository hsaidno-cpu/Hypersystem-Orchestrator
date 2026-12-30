# SYSDEV–HSO/HACP Implementation Workpackages

**Document ID:** HSO-ROADMAP-SYSDEV-HACP-001  
**Version:** 1.0.0  
**Status:** IMPLEMENTATION PLAN / NOT EXECUTED  
**Architecture baseline:** `architecture/SYSDEV-HSO-HACP-CO-DEVELOPMENT-BASELINE.md`  
**Canonical sequence:** HACP F0 P0.1–P0.5, then P1 as defined in `docs/HACP-IMPLEMENTATION-ROADMAP.md`  
**Approval authority:** GOV-01

## 1. Purpose and scope

This plan converts the SYSDEV–HSO/HACP architecture baseline into HSO-owned workpackages. It focuses on prerequisites that HSO must supply so SYSDEV can help engineer HSMART, HSO, BIM-SALABIM and explicitly enrolled repositories without creating a second control plane.

It is additive to the HACP roadmap. It does not reorder P0.1–P0.5, replace existing HACP contracts, authorize production execution, or claim any milestone as accepted.

The companion SYSDEV consumer workpackages are in BIM-SALABIM at `docs/sysdev/SYSDEV-HSO-EXECUTION-WORKPACKAGES.md`.

## 2. Dependency graph

```text
HSO-SYS-WP01 Contract / authority / baseline reconciliation (P0.1-P0.2)
        |
        +------------------------------+
        |                              |
        v                              v
HSO-SYS-WP02 Canonical Action Ledger   HSO-SYS-WP03 Policy / approval / nonce
        |                              |
        +---------------+--------------+
                        |
                        v
HSO-SYS-WP04 Reliable dispatch / fenced worker (P0.3-P0.5)
                        |
                        v
HSO-SYS-WP05 Provider-neutral adapter + receipt + independent verification (P0.5)
                        |
                        v
HSO-SYS-WP06 P1 hardening, event reliability and federation expansion

BIM-SALABIM SYSDEV-WP01/WP02 may develop in parallel using immutable local inputs.
SYSDEV-WP03 external execution depends on HSO-WP01..WP04.
SYSDEV-WP04/WP05 external verification/evidence depends on HSO-WP05.
SYSDEV-WP06 synchronization depends on HSO-WP02 and HSO-WP06.
```

The dependency graph distinguishes development readiness from execution readiness. HSO contract/schema work, local fixtures and test harnesses can be developed while other components are being implemented. External dispatch cannot bypass the dependency chain.

## 3. HSO workpackages

### HSO-SYS-WP01 — Canonical Action, Plan and authority contract reconciliation

**Maps to:** HACP P0.1 and P0.2; architecture layers H0/H1/H5.  
**Priority:** Critical path.  
**Dependencies:** Current-main/source/dependency reconciliation; no later HSO workpackage may assume this is accepted.

**Scope and outputs**
- Reconcile current HSO/HSMART/BIM source pins, ownership, existing contracts and open PR dependencies.
- Freeze the canonical Action, Plan, PolicyDecision, Approval, State and ExecutionReceipt semantics using existing HACP contracts and schemas.
- Define the SYSDEV proposal-to-HSO Action mapping, immutable target/scope/argument digest, idempotency/correlation identity and evidence requirements.
- Record repository-specific object format and revision validation; do not assume all repository SHAs are 40 hex.
- Define compatibility/versioning and invalidation when target, SHA, scope, policy, argument or required evidence changes.

**Acceptance criteria**
1. One canonical contract/index path exists; no second SYSDEV/Composio envelope, Action ledger or approval record is introduced.
2. Schemas reject unknown authority-bearing properties and invalid identifiers/digests; positive and negative fixtures cover required/optional fields and version compatibility.
3. A change to repository, operation, base/head revision, scope digest, arguments, policy version, approval expiry or relevant CI/evidence digest invalidates the affected approval binding.
4. SYSDEV can submit a typed proposal without creating an executable Action or implying approval.
5. All HSO/HSMART/BIM cross-references resolve to exact repository paths and pinned source revisions.

**Required evidence**
- Contract schema and fixture validation on exact PR head.
- Source-to-contract traceability matrix with file path/blob SHA.
- Compatibility and negative-test results.
- Review findings and unresolved contract deltas.
- Exact-SHA record for every repository touched.

**Exit condition:** P0.1 and P0.2 are explicitly accepted for the scoped Action family. Documentation-only or schema-only success is not P0.3 readiness.

### HSO-SYS-WP02 — Canonical PostgreSQL 16 Action Ledger and transactional dispatch state

**Maps to:** HACP P0.3; architecture layers H2/H3.  
**Priority:** Critical path.  
**Dependencies:** HSO-SYS-WP01.

**Scope and outputs**
- Implement the HSO-owned PostgreSQL 16 canonical Action Ledger.
- Persist Action identity, immutable digests, state transitions, attempts, approval references, evidence/receipt references, audit events and event sequence.
- Implement a transaction boundary that atomically persists the Action claim, idempotency/argument digest and outbox event before dispatch.
- Implement inbox deduplication and durable correlation for consumers/workers.
- Implement minimum lease/fencing primitives required for the first vertical slice.
- Keep worker-engine persistence and external-provider state as subordinate execution metadata.

**Acceptance criteria**
1. One transaction either commits the Action claim plus outbox event together or commits neither.
2. Duplicate Action/idempotency key with the same immutable argument digest is safely deduplicated; the same key with a different digest is rejected as conflict.
3. Concurrent claims cannot create two active dispatch owners for the same Action revision.
4. State transitions are versioned, validated and auditable; invalid transitions fail closed.
5. Crash/restart and transaction rollback tests prove no silent lost Action or untracked dispatch.
6. PostgreSQL 16 is the validated target; migrations, backup and restore procedures are evidenced.
7. No plugin, SYSDEV store, Kestra/Temporal database, Composio or Notion database becomes the canonical Action Ledger.

**Required evidence**
- Migration and schema digest bound to exact head.
- Transaction/concurrency/idempotency tests, including injected failure between commit and dispatch.
- Backup/restore and crash-recovery receipts.
- Query/read-back evidence for committed Action and outbox correlation.
- Exact-head CI jobs and test artifact digests.

**Exit condition:** P0.3 passes the minimum durability/idempotency/transaction acceptance. Local SQLite fixtures are not production ledger proof.

### HSO-SYS-WP03 — Policy, GOV-01 approval binding and durable nonce replay protection

**Maps to:** HACP P0.4; architecture layers H0/H1/H2.  
**Priority:** Critical path.  
**Dependencies:** HSO-SYS-WP01 and HSO-SYS-WP02 for durable approval/nonce state.

**Scope and outputs**
- Enforce A0–A3 risk, S0–S5 authority and G0–G5 evidence maturity as orthogonal dimensions.
- Bind GOV-01 approval to exact Action, Action digest, repository/target, operation, environment, base/head SHA where applicable, scope digest, argument digest, policy version, required CI/evidence digest, expiry and single-use nonce.
- Persist nonce consumption durably and atomically with authorization/dispatch decision.
- Define revocation, expiry, stale-evidence and approval invalidation behavior.
- Preserve GOV-01 as the sole human approval authority.

**Acceptance criteria**
1. Missing, expired, revoked, stale, mismatched or out-of-scope approval is denied.
2. Nonce reuse/replay is rejected across process restarts and concurrent requests.
3. Any bound target/SHA/scope/argument/policy/evidence mutation invalidates approval.
4. Policy cannot self-escalate autonomy or silently widen allowlists.
5. GOV-01 review and GOV-01 approval are separate persisted decisions.
6. Read-only operations can use a policy-defined non-human approval path only when the canonical policy explicitly permits it; provider OAuth connection alone never counts as GOV-01 approval.

**Required evidence**
- Positive authorization fixtures and negative tests for all binding dimensions.
- Concurrent replay and process-restart nonce tests.
- Durable nonce-consumption/read-back evidence.
- Audit trail linking Action, PolicyDecision, Approval, nonce and expiry.
- Exact-head CI and schema/test digests.

**Exit condition:** P0.4 policy and replay protection pass for the scoped risk/authority/evidence classes.

### HSO-SYS-WP04 — Reliable dispatcher, worker fencing and isolated execution lifecycle

**Maps to:** HACP P0.3 minimum primitives and P0.5 end-to-end slice; architecture layers H3/H4.  
**Priority:** Critical path.  
**Dependencies:** HSO-SYS-WP02 and HSO-SYS-WP03.

**Scope and outputs**
- Dispatch only durable, authorized outbox Actions.
- Use leased/fenced worker claims and stale-worker rejection.
- Persist stable workflow/execution correlation before retry decisions.
- Define deadlines, bounded attempts, retry ownership, cancellation, heartbeat, kill switch and resource ceilings.
- Reconcile target/provider state before any resubmission.
- Quarantine ambiguous results as OUTCOME_UNKNOWN/QUARANTINED.

**Acceptance criteria**
1. A worker cannot dispatch without a committed Action, valid policy decision and required approval.
2. An expired or superseded fencing epoch cannot write canonical Action state or accepted receipt.
3. Duplicate delivery is idempotent; duplicate worker claims cannot produce conflicting accepted execution.
4. There is exactly one HSO retry owner per Action execution path; child retries are disabled or explicitly bounded.
5. A lost submit/receipt response triggers lookup by stable correlation before any retry.
6. Unknown external outcome is quarantined; no blind retry or false success.
7. Cancellation and kill-switch behavior are authorized, auditable and tested.
8. Sandbox/network/resource restrictions are evidenced for the selected worker.

**Required evidence**
- Race/concurrency, stale-worker, lease-expiry, duplicate-delivery and cancellation tests.
- Injected timeout/lost-response/replay/failure recovery results.
- Worker identity, lease/fencing epoch, attempt and correlation in receipts.
- Network/resource policy artifacts and exact-head test runs.

**Exit condition:** scoped worker lifecycle is XR3-ready. Passing a local test runner does not prove a distributed worker pool.

### HSO-SYS-WP05 — Provider-neutral adapter, HACP receipt and independent verification vertical slice

**Maps to:** HACP P0.5; architecture layers H0–H5.  
**Priority:** Critical path proof.  
**Dependencies:** HSO-SYS-WP01 through HSO-SYS-WP04.

**Scope and outputs**
- Implement the HSO semantic capability contract and provider-neutral adapter boundary.
- Bind one named read-only GitHub capability to Composio as a replaceable provider binding. The adapter owns tool mapping; callers cannot submit arbitrary Composio tool slugs.
- Use the existing HACP envelope and receipt schemas.
- Keep credentials in the approved HSO secret/auth boundary; do not place tokens in envelopes, profiles, receipts, repository source or logs.
- Normalize provider output and retain provider-native IDs, argument/input digest, output digest and source revision.
- Perform independent GitHub target read-back using a separate read path.
- Let HSO Verification Engine decide canonical verification.

**Acceptance criteria**
1. A caller can request only stable semantic operation IDs from an allowlist; unknown and mutation operations fail closed.
2. Replacing Composio with a contract-conforming stub/provider binding does not require changes to SYSDEV or HSO business contract.
3. Repository owner/name and content/CI operations bind to immutable commit SHA; branch names cannot substitute for source identity.
4. Receipt is validated against the HACP schema and correlated to Action/Plan/revision/idempotency/capability/adapter/worker.
5. Independent read-back confirms target identity and exact revision; mismatch, missing evidence or receipt forgery prevents VERIFIED.
6. Composio/provider success alone never sets VERIFIED.
7. No SYSDEV direct Composio call, connection alias selection or credential access exists.

**Required evidence**
- Provider adapter contract and mapping digest.
- Exact-head allowlist and mutation-denial tests.
- Positive exact-SHA GitHub read-only invocation with provider-native IDs.
- HACP receipt schema validation and artifact digests.
- Independent target read-back and HSO verification record.
- Provider-binding substitution test or contract-level test harness.
- Host/runtime and credential-isolation evidence; otherwise remain NOT_RUN.

**Exit condition:** one named non-production capability is XR4 verified; this does not imply all integrations or production writes are accepted.

### HSO-SYS-WP06 — HACP P1 hardening and event-driven federation readiness

**Maps to:** HACP P1 and later approved increments; architecture layers H2–H5.  
**Priority:** After F0 acceptance.  
**Dependencies:** HSO-SYS-WP01..WP05 accepted for their declared scope.

**Scope and outputs**
- Harden event sequencing, schema evolution, idempotent consumers, replay, ordering and dead-letter/quarantine.
- Extend crash/concurrency/fault-injection, restore, audit retention and recovery.
- Provide read models/API contracts for SYSDEV Evidence Workbench without transferring Action authority.
- Extend multi-repository and named-host federation with explicit policy/identity/permission boundaries.
- Add operational SLO, alert, cost/resource and kill-switch telemetry.

**Acceptance criteria**
1. No event loss or duplicate state mutation under retry/replay/failover tests.
2. Schema version mismatch fails closed or follows a tested compatibility rule.
3. Every consumer can reconcile its cursor/event identity to HSO canonical state.
4. No global bidirectional overwrite or secondary ledger is introduced.
5. Backup/restore, retention, incident recovery and operational limits are tested.
6. Every host and repository is separately enrolled, scoped, observable and revocable.

**Required evidence**
- Event replay/order/duplicate/mismatch test matrix.
- Disaster recovery/restore receipts.
- SLO, resource, cost and retention evidence.
- Cross-repository exact-SHA manifests and HSO read-back.
- Independent review and GOV-01 decision records as required.

**Exit condition:** P1 readiness is demonstrated for each named event/host integration. It does not automatically authorize all-system synchronization.

## 4. Exact-SHA implementation evidence contract

Every future WP implementation record must carry these fields. Unknown fields remain `NOT_RUN` or `NOT_AVAILABLE`; they must not be filled with inferred values.

| Field | Requirement |
|---|---|
| `workpackage_id` | Stable WP ID from this plan. |
| `repository_full_name` | Exact target repository. |
| `base_ref` / `base_sha` | Ref and exact immutable base commit read at execution start. |
| `head_ref` / `head_sha` | Candidate branch and exact commit under test/review. |
| `git_object_format` | Repository's declared SHA-1 or SHA-256 object format; do not assume a universal length. |
| `scope_digest_sha256` | Digest of normalized scope, allowed/excluded paths and operation. |
| `changed_files` | Path, status, old/new blob IDs and relevant byte/digest metadata. |
| `dependency_pins` | Exact commit/schema/version for every cross-repository dependency. |
| `action_id` / `plan_id` | HSO canonical identity where a governed Action exists. |
| `policy_decision_id` / `approval_id` / `nonce_consumption_ref` | Required policy/approval evidence; explicit NOT_REQUIRED only when canonical policy says so. |
| `workflow_run_id` / `job_ids` | CI evidence executed on exactly `head_sha`. |
| `test_receipts` | Command, tool versions, environment, fixtures, exit code, logs and artifact digest. |
| `execution_receipt` | HACP receipt with Action, capability, adapter, worker and correlation identity. |
| `target_readback` | Independent provider/target read-back with exact target and digest. |
| `verification_record` | HSO Verification Engine result and verifier identity. |
| `review_record` | Review independent of author/executor; GOV-01 role preserved. |
| `residual_risks` | Open, deferred, blocked and inconclusive findings. |

CI must prove the tested workflow head equals the recorded candidate head. A green check on a different SHA is stale evidence. A PR merge, by itself, is not acceptance.

## 5. Cross-repository coordination rules

- This HSO plan owns HSO/HACP implementation work only.
- BIM-SALABIM owns SYSDEV engine implementation and consumer integration work.
- HSMART owns its architecture/governance source; SYSDEV's cross-repo work must comply with the HSMART contract and any target-specific policy.
- Multi-repository Actions have per-repository source pins, object formats, scopes and receipts. Never substitute one repository's SHA for another.
- Cross-repo dependency updates are explicit WP dependencies and must be revalidated when any pinned commit changes.
- No HSO main merge, deployment, credential/permission/ruleset/autonomy change or capability registration is authorized by this plan.

## 6. Current planning evidence and status

Planning source pins at creation:

- HSO main: `4917b69e676b29a1d5b4d81a847183243232d328`
- HSMART main: `44a87562ae071fdbd419669ba05bcaa45df34c82`
- BIM-SALABIM main: `6073f8b8e19fe60c149a581403e5f3ade38e4d11b3a920ab571697a755e696ca`

This change creates architecture and workpackage documentation only. No HACP kernel, database migration, worker, adapter runtime, cross-system event transport, external side effect, host invocation, benchmark or registry registration was executed here. The implementation WPs remain PLANNED/NOT_RUN until their own exact-head evidence packages are produced and accepted.
