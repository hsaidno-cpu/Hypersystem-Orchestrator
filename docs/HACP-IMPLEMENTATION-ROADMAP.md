# HACP Implementation Roadmap

**Document ID:** HSO-ROADMAP-HACP-001  
**Version:** 1.6.0  
**Status:** PROPOSED / NOT-IMPLEMENTED  
**Parent architecture:** HSO-ARCH-HACP-001  
**Approval authority:** GOV-01

This roadmap translates the target architecture into evidence-gated implementation. It does not authorize a main merge, production deployment, credential activation, production side effects, or autonomy escalation. The sequence prioritizes HSO ownership, canonical state, deterministic policy and exact human approval before autonomous work is expanded.

| Priority | Scope | Acceptance gate |
|---|---|---|
| F0 — Foundation closure (P0.1–P0.5) | Reconcile baseline and dependencies; freeze canonical contracts; implement the minimum durable HSO PostgreSQL 16 Action Ledger, transactional inbox/outbox, pre-dispatch claim/idempotency and leases; enforce A0–A3, S0–S5 and G0–G5 with exact-scope GOV-01 approval and durable nonce; prove one private non-production FastAPI → HSO PostgreSQL/outbox → Temporal Action Workflow → LangGraph → OpenHands disposable workspace → Dagger pipeline → Kestra operational child flow → HSO independent verification slice | All five P0 sub-gates pass sequentially on exact-SHA evidence; final VERIFIED state is assigned only by independent HSO read-back; no production side effect |
| P1 — Persistent HACP Core | Expand the foundational ledger into complete durable lifecycle, schemas, transaction boundaries, recovery, audit, retention, read models and concurrency/fault handling | Durable state, inbox/outbox, idempotency, leases/fencing and receipts survive crash/replay/concurrency/restore tests |
| P2 — HSAR-SOM Integration | Integrate SOM as advisory, evidence-bound task leadership/collaboration resolver; validate its receipt, freshness and graph/task/scope digests | Unsupported, stale or mismatched proposals fail closed; SOM never grants authority, approves, dispatches or sets HSO state |
| P3 — Adapters & Workers | Expand named provider adapters and isolated worker pools beyond the five-tool F0 engineering automation slice | Each operation has explicit identity, allow-list, least privilege, idempotency, receipt, and independent target read-back |
| P4 — Policy-Based Human Approval & Recovery | Harden approval issuance/signing, nonce/expiry/revocation, key rotation, checkpoints, recovery, independent verification and external audit anchoring | Stale, replayed, altered, expired or widened approvals are rejected; recovery is bounded and auditable |
| P5 — Continuous Hyperloop | Operate OBSERVE → RECONCILE → DIAGNOSE → PLAN → POLICY GATE → APPROVE WHEN REQUIRED → EXECUTE → VERIFY → RECORD → LEARN within accepted boundaries | No silent event loss; uncertainty pauses; kill switch, SLO and cost ceilings pass; no self-modifying policy |
| P6 — Multi-host Operations | Federate approved execution across named hosts and worker pools without splitting HSO authority | Every host is enrolled, scoped, observable and revocable; one canonical HACP Action Ledger remains |

## Dependency rules

1. F0 is the mandatory foundation gate. Its P0.1–P0.5 sub-gates are strictly sequential; P1–P6 cannot bypass or compensate for a failed F0 gate.
2. F0 includes the minimum durable Action claim/idempotency, transactional outbox, exact-scope policy/approval with durable nonce consumption, and independent HSO verifier required for P0.5. These are not deferred to P1 or P4.
3. P1 expands and hardens the durable core; P4 expands policy-based approval and recovery. The phase split does not move minimum F0 acceptance prerequisites.
4. HSO PostgreSQL is the canonical HACP operational store. Kestra's internal database remains execution metadata only. Supabase is a domain/read-model service, not a competing Action Ledger.
5. Before dispatch, one PostgreSQL transaction must persist the Action claim, immutable idempotency key/argument digest and outbox event. Dispatch is performed by a leased/fenced worker from that durable outbox.
6. Persist the Kestra execution correlation (external correlation key and returned execution ID) before any retry/replay decision. If the submit response or receipt is lost, query Kestra by the stable external correlation/idempotency key and reconcile the unique existing execution. Never blindly resubmit an ambiguous non-idempotent action; if the execution cannot be uniquely identified, set OUTCOME_UNKNOWN and quarantine.
7. Kestra and workers remain on a private network. HSO policy and approval are evaluated before a workflow is submitted.
8. A1 automation is enabled only for named allow-listed reversible operations after S0-S5, target policy and the relevant G gate are reconciled. Reversibility alone is not authorization.
9. A2 requires GOV-01 approval bound to Action ID, repository/environment/target, operation, exact SHA where applicable, scope digest, evidence digest, expiry and nonce.
10. A3 is deny-by-default. Hard-deny operations remain prohibited even if a generic approval exists; any permitted exception must be one-time and exact-scope.
11. P2 SOM remains advisory. It cannot issue approval, grant permissions, dispatch, or set VERIFIED.
12. Every phase preserves no self-modifying policy, no implicit second approver, and no automatic promotion to a higher autonomy gate.

## First end-to-end vertical slice

1. Observe one allow-listed GitHub repository at an exact SHA; reconcile canonical source metadata and calculate a source digest.
2. Compile one immutable Action/Plan with exact target, scope, argument digest and acceptance criteria.
3. **Before dispatch**, atomically persist the Action claim, stable idempotency key, argument digest, policy/approval reference and outbox event in HSO PostgreSQL. A worker may dispatch only after acquiring a valid lease/fencing token for that outbox record.
4. Evaluate A0–A3 policy and S0–S5 authority with G0–G5 evidence maturity; validate the exact-scope GOV-01 approval and consume its nonce durably when approval is required.
5. Start one Temporal Action Workflow using stable ID hacp-action/{action_id}/{plan_revision}. Persist the Workflow ID and confirmed Run ID; query the same Workflow ID if the start response is lost.
6. Run LangGraph, OpenHands and Dagger through separately versioned Temporal Activities. Each child adapter persists stable correlation and returns an Action/Plan/source/adapter/input/output digest-bound receipt.
7. Invoke one harmless, version-pinned Kestra operational child flow from a Temporal Activity. Persist the external correlation and Kestra execution ID before polling or retry. Query the existing execution after a lost response; do not resubmit blindly.
8. Receive and validate all engine receipts. Any execution that cannot be uniquely reconciled becomes OUTCOME_UNKNOWN and is quarantined.
9. HSO's independent verifier reads the actual target outside the worker's self-report, checks the expected digest/acceptance criteria, then persists verification evidence and the final state/audit chain.
10. Project read-only status in self-hosted Mission Control; replay the source event and inject failures to prove deduplication, no duplicate side effect and bounded recovery.

Acceptance requires a reproducible transcript, exact commit, durable pre-dispatch claim/idempotency record, Kestra execution correlation, receipt, independent verification receipt and PostgreSQL read-back. A mocked connector or Kestra green status alone is not a live provider integration or HACP closure.

## Current blockers and non-claims

- PR #66 HSAR was merged at `ad2fae9a52ada358f633dcf28709a480b2af1eb4`. PR #69 ESRO remains stacked on the original #66 head and must be retargeted/reconciled to refreshed main before its own review/decision. PR #70 HACP must be reconciled after the #69 dependency transition before HACP changes shared catalog, routing, capability, policy or Mission Control files.
- HACP FastAPI endpoints, PostgreSQL Action Ledger migrations and transactional outbox/inbox are NOT_IMPLEMENTED.
- Kestra installation, private network, separate Kestra persistence and HSO adapter are NOT_CONFIGURED.
- The existing Next.js Mission Control application is present, but its self-hosted Docker deployment is NOT_VERIFIED.
- Caddy, Prometheus, Grafana and OpenBao are proposed components; none is claimed provisioned by this documentation change.
- Generic plugin dispatch, production adapters and autonomous production execution are NOT_ENABLED.
- G0-G5 remain PROPOSED / NOT_ASSESSED until their evidence packages exist.

## Status vocabulary

- PROPOSED: design or implementation proposal.
- IMPLEMENTED: code exists on a named branch.
- CI_VERIFIED: tests pass on the exact tested commit; this does not imply merge or deployment.
- DEPLOYED: a named environment has a verified deployment receipt.
- VERIFIED: independent acceptance evidence passes the declared gate.
- APPROVED: GOV-01 explicitly authorized the exact Action ID, target and scope.

Never collapse these into a single completion percentage.


## P0 acceptance lock — strict sequence

The owner-directed P0 order is locked as five sequential sub-gates. See [HACP P0 Reconciliation & Contract Freeze](HACP-P0-RECONCILIATION-AND-CONTRACT-FREEZE.md) for the exact main/PR SHAs, CP-01..CP-09 compatibility matrix, six contract requirements and acceptance definitions. See [HACP Data Authority & Cutover Decision](HACP-DATA-AUTHORITY-CUTOVER-DECISION.md) for the proposed Notion archive, Supabase auxiliary-service boundary, PostgreSQL 16 target requirements and migration/rollback plan. The physical PG16 host remains NOT_SELECTED and GOV-01 ratification is pending.

1. **P0.1 — Baseline and compatibility reconciliation:** CP-01..CP-09 + latest main + PR #66 HSAR + PR #69 ESRO + PR #70 HACP. Capture exact refs, file overlaps, dependencies and source-of-truth migrations. Repeat against refreshed main after each dependency merge. Current disposition: PR #66 merged; PR #69/#70 and data-authority/PG16 placement remain unresolved; acceptance blocked.
2. **P0.2 — Contract freeze:** Action, Plan, ExecutionReceipt, State, Approval and PolicyDecision. Extend existing contracts rather than fork them. Add HACP YAML/schema/transition validation and negative tests.
3. **P0.3 — PostgreSQL Action Ledger:** HSO PostgreSQL 16, transactional inbox/outbox, distributed idempotency, worker leases/fencing and durable state transitions.
4. **P0.4 — Policy and approval:** A0-A3 risk classification + S0-S5 authority + G0-G5 evidence gate; all dimensions are independent and fail-closed. Add exact-scope GOV-01 approval and durable nonce replay defense.
5. **P0.5 — Non-production engineering automation slice:** HSO FastAPI → PostgreSQL/outbox → Temporal Action Workflow → LangGraph → OpenHands → Dagger → Kestra operational child flow → engine-neutral receipts → HSO independent verification → PostgreSQL read-back. No child engine or LLM self-report can set VERIFIED.

No later sub-gate may start by assuming an earlier gate passed. The sequence does not itself authorize merge, deployment, credential activation or autonomy expansion.


## 10. Historical P0.1 current-main reconciliation — 1 December 2026 (superseded by §11)

**Technical baseline:** RECONCILED. **P0.1 acceptance:** BLOCKED.

- Current HSO main: 2ef1837ab1487b0179aa7984a7a063f1c103da90.
- PR #66 HSAR is merged at ad2fae9a52ada358f633dcf28709a480b2af1eb4.
- PR #78 HSAR-SOM is merged at f981111c4571e2925e20fa71875e030c7275f558. It remains planning-only; its signed-evidence collection and live invocation gates are not accepted.
- PR #69 ESRO is rebased on current main at 5be5f8bb2708a707e5fb9727157392d1383d1dca. It remains unmerged; exact-head CI and formal review are required.
- PR #70 HACP is refreshed above the PR #69 dependency branch. It remains unmerged and does not authorize implementation or runtime activation.

### Current blockers

1. GOV-01 ratification of HSO-HACP-DACD-001 remains pending.
2. Physical HSO-controlled PostgreSQL 16 host/provider/account/region/private endpoint remains NOT_SELECTED.
3. Mission Control publisher configuration on main has previously failed closed because HSO sync URL/token were not configured. No credential was provisioned or modified.
4. Exact-head CI for the rebased PR #69 and refreshed PR #70 must be collected; prior-head runs are not transferable.
5. HSAR-SOM operational evidence, host invocation and independent acceptance remain NOT_RUN / NOT_ACCEPTED.

P0.2 contract freeze, P0.3 PostgreSQL ledger, P0.4 policy/approval service and P0.5 five-tool engineering automation slice remain NOT STARTED. A later phase cannot bypass a failed P0.1 acceptance gate.


## 11. Current phase and repository checkpoint — 6 December 2026

This checkpoint supersedes the earlier phase/status statements above without deleting their historical evidence.

### Phase model

- **F0 — Foundation closure:** P0.1–P0.5, in strict order. P0.1 baseline and integration acceptance remain BLOCKED; P0.2–P0.5 remain NOT STARTED.
- **P1 — Persistent HACP Core.**
- **P2 — HSAR-SOM Integration (advisory only).**
- **P3 — Adapters & Workers.**
- **P4 — Policy-Based Human Approval & Recovery.**
- **P5 — Continuous Hyperloop.**
- **P6 — Multi-host Operations.**

The minimum durable Action claim/idempotency, policy/approval with durable nonce consumption and independent verifier are F0 prerequisites. P1/P4 expand these controls; they do not defer them.

### Current repository facts

- HSO main: `bab0665e817487f68274cb6dc93b15be6bef9440`.
- PR #66 HSAR merged at `ad2fae9a52ada358f633dcf28709a480b2af1eb4`.
- PR #69 ESRO merged into main; its result is included in the current main SHA.
- PR #70 HACP remains OPEN / DRAFT / NOT MERGED. Base at checkpoint start: `bab0665e817487f68274cb6dc93b15be6bef9440`; head at checkpoint start: `6f49183b348cda7ec8dbe5b1286f34eb9f5560c4`.
- HSO PostgreSQL 16 target remains NOT_SELECTED / NOT_PROVISIONED. Supabase PG17 is not a substitute. No HACP runtime or cutover is claimed.

### Acceptance boundary

F0 is not closed. No P0 gate is promoted by this roadmap revision. No merge, database provisioning/migration, credential change, deployment or autonomy increase is authorized by this documentation update.

## 12. Engineering automation stack adoption — 6 December 2026

This addendum is governed by ADR HACP-ENGINEERING-AUTOMATION-STACK-ADOPTION-001. It supersedes the Kestra-primary P0.5 sequence described in earlier sections while preserving historical records.

### Revised F0 and P0.5 scope

F0 continues to close P0.1–P0.5 strictly sequentially. P0.5 now proves the following non-production path:

1. HSO FastAPI validates the request and commits Action, Plan, PolicyDecision, idempotency claim and transactional outbox in HSO PostgreSQL.
2. The dispatcher starts exactly one Temporal Action Workflow using a stable Workflow ID derived from Action ID and Plan revision. A lost start response is reconciled by querying that ID.
3. LangGraph runs a bounded cognitive graph with persistent PostgreSQL checkpointing. Its output is a proposal, not authorization.
4. OpenHands SDK/Agent Server applies a bounded patch in a disposable, rootless or equivalently isolated workspace. No protected branch, merge, deploy or production credential is available.
5. Dagger runs pinned reproducible validation/security/SBOM steps against the immutable patch digest.
6. A Temporal Activity invokes one harmless, version-pinned Kestra operational child flow. The initial Kestra OSS pilot is colocated; remote workers are blocked until secure transport and worker identity are proven.
7. Each child adapter returns a normalized receipt bound to Action, Plan, capability/source/adapter version, correlation, attempt and input/output digests.
8. HSO CP-07 independently reads back the target and evidence. Only HSO may assign VERIFIED and later CLOSED.

Temporal owns the parent Action retry lifecycle. Child engine retries must be disabled or tightly bounded to avoid retry multiplication. Before every retry, adapters reconcile the existing workflow/child execution by stable correlation. An ambiguous outcome becomes OUTCOME_UNKNOWN and is quarantined; blind resubmission is prohibited.

### Dependencies and gate order

- P0.1 baseline and dependency acceptance remains a prerequisite.
- P0.2 freezes the canonical HACP entity contracts plus the Engineering Automation Envelope, Receipt and Capability Probe contracts.
- P0.3 implements HSO PostgreSQL Action Ledger, transactional inbox/outbox, idempotency, leases/fencing and durable workflow correlation.
- P0.4 implements A0–A3, S0–S5 and G0–G5 policy, exact-scope GOV-01 approval and durable nonce replay defense.
- Only then may P0.5 run the non-production five-capability fixture.

### Adoption status

The five tools remain PROPOSED / NOT INSTALLED / NOT CONFIGURED / NOT VERIFIED. Upstream SHA values in the source/license manifest are immutable audit snapshots, not qualified release pins. Recursive license review, dependency lock, SBOM, vulnerability scan, provenance and adapter tests are required before runtime qualification.

P0.1 remains BLOCKED; P0.2–P0.5 remain NOT STARTED. The revised design does not authorize infrastructure provisioning, credentials, migration, merge, deployment, production write or autonomy expansion.
