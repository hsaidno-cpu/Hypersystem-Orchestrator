# HACP P0 Reconciliation & Contract Freeze

**Document ID:** HSO-P0-HACP-001  
**Version:** 1.0.6  
**Status:** BASELINE CAPTURED / P0 ACCEPTANCE NOT PASSED  
**Owner:** HSO / GOV-01  
**Architecture:** HSO Autonomous Control Plane (HACP) v1.4  
**Inspection date:** 2026-12-06

> This document locks the order and evidence required for HACP P0. It records a read-only reconciliation snapshot. It does not authorize merge, production changes, credential provisioning, Kestra deployment, or autonomy expansion.

## 1. Locked execution order

The five gates below are strictly sequential. A later gate cannot compensate for a failed or skipped earlier gate.

| Gate | Work | Acceptance condition | Current disposition |
|---|---|---|---|
| P0.1 — Baseline and compatibility reconciliation | Reconcile CP-01..CP-09, latest main, PR #66 HSAR, PR #69 ESRO, PR #70 HACP, source-of-truth and Mission Control boundaries | Exact SHA inventory, ownership/contract matrix, PR overlap and dependency plan, unresolved conflicts explicitly dispositioned; re-run after the dependency stack changes main | BASELINE CAPTURED / ACCEPTANCE BLOCKED |
| P0.2 — Contract freeze | Freeze versioned Action, Plan, ExecutionReceipt, State, Approval and PolicyDecision contracts | One canonical schema for each entity; version rules, state transitions, positive/negative tests and compatibility mapping pass | NOT STARTED |
| P0.3 — Durable PostgreSQL Action Ledger | Implement HSO PostgreSQL 16 models/migrations, inbox/outbox, distributed idempotency, leases/fencing and state transitions | Atomic state + outbox, duplicate/replay/concurrency/crash/recovery tests, read-back and migration rollback pass | NOT STARTED |
| P0.4 — Policy and GOV-01 adapter | Implement A0-A3 action-risk decisions together with S0-S5 authority enforcement and exact-scope GOV-01 approval | Deny-by-default; two dimensions evaluated independently; stale, mismatched, expired, replayed and widened approvals rejected | NOT STARTED |
| P0.5 — Non-production engineering automation slice | HSO FastAPI → PostgreSQL/outbox → Temporal Action Workflow → LangGraph → OpenHands disposable workspace → Dagger pipeline → Kestra operational child flow → engine-neutral receipts → HSO CP-07 independent verification → PostgreSQL read-back | One fixture run exercises all five capabilities, handles duplicates/restarts/lost receipts, and assigns VERIFIED only after independent HSO read-back | NOT STARTED |

**Sequence status:** LOCKED BY OWNER.  
**Implementation status:** NOT STARTED.  
**No step authorizes a main merge or production effect by itself.** Each repository change still requires an exact-head decision and the applicable GOV-01 approval.

## 2. Repository baseline snapshot

### 2.1 Main

- Repository: [hsaidno-cpu/Hypersystem-Orchestrator](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator)
- Current main SHA at inspection: `bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2`
- Branch protection read: `protected=true`
- Main had not advanced from the base used by the HACP v1.1 documentation PR at the inspection time.

The baseline is pinned to this SHA, not to a moving branch label. P0.1 must be repeated against the new main SHA after each dependency PR is merged or retargeted.

### 2.2 HSAR PR #66

- [PR #66 — HSAR Data Intelligence & Analytics](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/66)
- State: OPEN / DRAFT / NOT MERGED; mergeable snapshot: true.
- Base: `main` at `bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2`.
- Head: `df8d4b05ed233f3eca332b160ebd08a3f8a1a9d2`; 6 commits ahead, 0 behind at inspection.
- Changed files: 10.
- Scope: HSAR analytics integration contract, responsibility matrix, distribution registry, routing policy, instruction snapshot, plugin catalog, data-analytics handoff schema, private package pointer and routing tests.
- New route: `plugin.data_analytics` with HSAR as primary owner. The PR explicitly records that the authenticated HSAR runtime adapter is absent; invocation must remain `BLOCKED_CAPABILITY`.
- Exact-head CI: Catalog/distribution validation [run #46151131993](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46151131993) SUCCESS; Mission Control synchronization [run #46151132014](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46151132014) SUCCESS. P0 Remote MCP skill invocation was SKIPPED. The two Vercel checks were FAILURE with the provider's build-rate-limit response. No GitHub review submissions were present in the inspected PR review list.

### 2.3 ESRO PR #69

- [PR #69 — External Security Research Orchestrator](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/69)
- State: OPEN / DRAFT / NOT MERGED; mergeable snapshot: true.
- Base: PR #66 head `df8d4b05ed233f3eca332b160ebd08a3f8a1a9d2`.
- Head: `a96d42042420ca28b19393365de874598e0b92d4`; 11 commits ahead, 0 behind its PR #66 base at inspection.
- Net changed files: 7.
- Scope: README, plugin positioning, distribution registry, routing policy, plugin catalog, ESRO operating contract and private source pointer.
- New route: `security.external_assessment` with ESRO as primary owner and Evaluator Team as a conditional report-quality specialist. The route is declarative only; generic plugin dispatch/host invocation remains blocked pending a verified adapter and receipt.
- Exact-head workflow run returned by the PR-run lookup: Mission Control event-ingestion [run #46339354172](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46339354172) SUCCESS; scheduled reconciliation was SKIPPED because the run was event-triggered. No catalog/distribution validation run was surfaced for this exact head in the current-head run lookup; do not infer that catalog validation passed. Vercel Mission Control was SUCCESS and Vercel HSO was FAILURE. No GitHub review submissions were present in the inspected PR review list.

### 2.4 HACP PR #70

- [PR #70 — HACP architecture v1.1](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/70)
- State: OPEN / DRAFT / NOT MERGED; mergeable snapshot: true.
- Base: `main` at `bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2`.
- Head before this P0 reconciliation document: `e93c0fb6bbbdcef0d27aa50652f2c09a081a67b7`; 8 commits ahead, 0 behind at inspection.
- Existing five-file diff: README, HACP architecture, HACP subsystem registry, HACP autonomy gates and HACP roadmap.
- The README is also changed by PR #69. This is a same-file integration dependency even though the edits are in different logical sections. Rebase/retarget and exact-head regression are required after the #66/#69 stack changes main.
- Exact-head Catalog/distribution validation [run #46349509270](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46349509270) SUCCESS; Mission Control event-ingestion [run #46349509272](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46349509272) SUCCESS. P0 Remote MCP invocation was SKIPPED. Vercel HSO was FAILURE and Mission Control was SUCCESS.
- These existing workflows did not validate the newly added HACP YAML registry/gate contract or a HACP Action/Plan/Receipt schema. A dedicated HACP contract-validation job is required by P0.2.

## 3. PR dependency and overlap decision

The inspected branch relationship is:

```text
main (bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2)
  └── PR #66 HSAR (df8d4b05ed233f3eca332b160ebd08a3f8a1a9d2)
        └── PR #69 ESRO (a96d42042420ca28b19393365de874598e0b92d4)

main (bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2)
  └── PR #70 HACP (e93c0fb6bbbdcef0d27aa50652f2c09a081a67b7)
```

The following files are modified by both #66 and #69:

- `catalog/distribution-registry.json`
- `catalog/hso-routing-policy.json`
- `catalog/plugins.json`

This is an intentional stacked dependency: PR #69's base equals PR #66's head. The required integration order is:

1. Review and decide PR #66 against its exact head.
2. If accepted and merged by GOV-01, refresh main and retarget/rebase PR #69 onto the new main. Reconcile its three shared registry files against the merged HSAR entries.
3. Run catalog/distribution, contract, route and Mission Control validation on the exact PR #69 head; do not reuse a run from its former base.
4. If accepted and merged by GOV-01, refresh main again.
5. Retarget/rebase PR #70 onto the refreshed main; reconcile its README addition with the ESRO README edits, inspect the complete net diff and rerun all required checks on the new HACP head.

This is a dependency strategy, not an approval or merge instruction. Do not merge, retarget, force-push or bypass a required gate merely because GitHub currently reports `mergeable=true`.

## 4. CP-01..CP-09 compatibility reconciliation

HACP must extend these existing logical responsibilities. It must not create a parallel set of authorities.

| Existing CP | Canonical responsibility in main | HACP treatment | Known implementation boundary |
|---|---|---|---|
| CP-01 Intake & Scope Gate | Outcome, target, scope, constraints and stop rules | HACP Intake owns the Action request and immutable target/scope envelope | Existing intake is distributed across governance/handoff contracts; no HACP API |
| CP-02 Catalog & Provenance Resolver | Plugin identity, exact source/version/commit, rights and provenance | HACP Source Reconciler and Capability Registry consume this authority | Catalog and source registries exist; catalog status is not live invocation |
| CP-03 Eligibility & Capability Gate | Actual capability, adapter, permission, environment and readiness | HACP Policy Engine consumes the eligibility result; it cannot manufacture readiness | Built-in sandbox probes exist; generic plugin dispatch remains unavailable |
| CP-04 Route Arbitration | Exactly one primary owner plus justified specialists | HACP Route Arbiter extends the existing route policy | PR #66 and #69 add declarative routes; HSAR/ESRO host invocation remains unverified |
| CP-05 Plan & Dependency Coordinator | Validate DAG, ordering, bounded dispatch and execution receipt | HACP Plan Compiler and Workflow Adapter reuse CP-05 interfaces | Plan-only compiler and serial sandbox dispatcher exist; no distributed scheduler |
| CP-06 Handoff & State Manager | Workflow envelope, dependencies, idempotency and replay safety | HACP State Manager evolves the existing state contract | Runtime envelope exists; SQLite `package_runs` is local single-runner state; no distributed transactional Action Ledger/outbox/inbox |
| CP-07 Evidence & Quality Gate | Independent target read-back and acceptance evidence | HACP Verification Engine owns the only final VERIFIED decision | SHA-256 read-back exists for sandbox targets; production/worker external read-back is not established |
| CP-08 Roadmap & Change Bridge | PRE roadmap, progress and SDO source-change handoff | HACP records references and emits controlled projections/events | Current bridge is procedural; no general cross-ecosystem event service |
| CP-09 Governance & Observability | Authority, policy, audit, evidence, recovery and monitoring | HACP Policy/Approval/Audit/Observability modules extend, not replace, CP-09 | JSONL hash chain and local HMAC verifier exist; no central replay-resistant approval issuer or external immutable audit anchor |

### 4.1 Existing contract inventory to preserve and extend

The current main baseline already contains:

- `contracts/hso-workflow-plan.schema.json`: declarative plan-only DAG contract.
- `contracts/hso-runtime-workflow.schema.json`: supervised runtime workflow envelope v1.0.0.
- `contracts/plugin-handoff.schema.json`: plugin-to-plugin handoff and epistemic/capability states.
- `governance/hso-execution-policy.json`: deny-by-default policy with S0-S5 authority, allow-listed actions, bounded retry and a scoped HMAC approval receipt.
- `catalog/hso-runtime-capabilities.json`: registered built-in sandbox/verifier and one exact SKILL ANALYZER Remote MCP capability.
- `catalog/hso-routing-policy.json`: CP-01..CP-09 and declarative task routes.

These are canonical existing interfaces. P0.2 must version-forward or explicitly adapt them. It must not create a second workflow envelope, competing authority ladder, or parallel route registry.

### 4.2 State model and implementation mismatch

The CP architecture defines the target work-package lifecycle:

`RECEIVED → TRIAGED → ROUTED → PLANNED → AUTHORIZATION_PENDING → DISPATCHED → EXECUTING → EVIDENCE_PENDING → VERIFIED → CLOSED`

Existing non-success states include `BLOCKED`, `REJECTED`, `PARTIAL`, `FAILED` and `UNVERIFIABLE`.

The current SQLite runtime uses narrower package-run statuses such as `RUNNING`, `SUCCEEDED`, `OUTCOME_UNKNOWN`, `PARTIAL_MANUAL_REVIEW` and `FAILED_VERIFICATION`. They are execution/recovery states, not substitutes for the full HSO Action lifecycle. P0.2 must explicitly map them to the canonical aggregate state. In particular, `SUCCEEDED` means the handler completed; it does not mean `VERIFIED`.

## 5. Source-of-truth reconciliation

The HACP target selects HSO-owned PostgreSQL 16 as the canonical operational store for Action, Plan, Approval, PolicyDecision, capability readiness, canonical lifecycle state and audit sequence. Kestra's own persistence remains execution metadata only.

The inspected main baseline has additional existing records that must be migrated or demoted deliberately:

- The Mission Control foundation migration creates Supabase tables including `hso_integration_events`, `hso_sync_runs`, `hso_work_items`, `hso_executions`, `hso_evidence_records` and `hso_decisions`. These currently support event inbox, sync, normalized work-item/execution/evidence and decision projections.
- The same migration registers a Notion HSO Workflow Execution Ledger as a source with role `execution_records`.
- `apps/mission-control/README.md` currently states that Notion owns the execution ledger, Supabase stores normalized read-model projections/webhook inbox/sync audit, and Vercel hosts Mission Control.

These current roles differ from the HACP target. P0.1/P0.2 must produce a data-authority and migration decision that:
1. preserves existing Notion execution history and its provenance;
2. establishes PostgreSQL HSO as the canonical ledger for new HACP Actions only after schema, backup, migration and read-back acceptance;
3. defines whether the existing Supabase tables become read projections/event transport or are migrated into the chosen HSO PostgreSQL deployment;
4. prevents Supabase or Notion from independently authoring HACP Action status after cutover; and
5. records reconciliation/rollback logic so no history is silently discarded.

Do not assume that the existing Supabase-managed PostgreSQL database is automatically the selected HSO-owned PostgreSQL 16 target. That is a deployment/ownership decision, not a naming shortcut.

Mission Control is currently deployed/structured around Supabase Auth and Vercel according to its README. Self-hosted Docker + Caddy is the target architecture, not the present deployment state. Migration must preserve authentication, RLS, service-role isolation, source freshness and operator access.

## 6. P0.2 contract-freeze requirements

The six canonical contracts must share Action identity, digest semantics, source versioning and state/approval references.

| Contract | Required minimum fields/semantics | Non-negotiable rule |
|---|---|---|
| Action | Immutable `action_id`, case/requester, intent, primary owner, target/environment, operation, capability identity, A0-A3 class, S0-S5 authority, scope/argument digests, policy version and timestamps | Create durable Action record before any side effect; amendments produce a new version/event, not silent mutation |
| Plan | `plan_id`, `action_id`, schema version, ordered DAG, dependencies, owner, input/output contracts, target digest, acceptance criteria and plan digest | Plan is immutable once submitted for execution; any material change invalidates approval and requires a new digest |
| ExecutionReceipt | Action/Plan correlation, backend and adapter revision, Kestra workflow/execution IDs, attempt, worker identity, input/output digest, timestamps, engine terminal status, logs/evidence locator | Receipt reports what the execution backend/worker claims and observed; it cannot set HSO `VERIFIED` |
| State | Aggregate lifecycle state, monotonically increasing version/sequence, transition actor, reason, event ID, timestamp, prior-state digest and evidence reference | State changes are append-only/auditable; illegal transitions and stale writes are rejected |
| Approval | GOV-01 identity, Action ID, exact repository/environment/target, operation, base/head SHA where applicable, scope/argument digest, policy version, CI/evidence digest, expiry, unique nonce and signed receipt | Exact-scope, one-time approval; persist nonce consumption and reject replay, stale SHA, altered scope or widened target |
| PolicyDecision | Allow/deny/approval disposition, Action ID/digest, A0-A3 class, S0-S5 authority, environment, capability state, G0-G5 gate, policy version/digest and machine-readable reason codes | Deterministic and fail-closed; record both risk class and authority dimension without conflating them |

A0-A3 and S0-S5 are independent dimensions. Do not define a 1:1 mapping. A decision is permitted only when every applicable dimension passes: action class, authority, capability, environment, exact scope, autonomy gate and approval. The strictest applicable rule wins.

P0.2 must also define canonical status enums, error codes, event envelope, idempotency key and digest canonicalization. It must include schema validation and negative tests. Existing CI does not currently prove these HACP contracts; add a dedicated HACP validation job that parses the HACP YAML registry/gates and validates all canonical schemas and transition rules.

## 7. P0.3 PostgreSQL Action Ledger acceptance

- Use PostgreSQL 16 with Alembic migrations in the HSO-owned deployment selected by the architecture decision.
- Persist Action, Plan, StateTransition, Approval, PolicyDecision, CapabilitySnapshot, WorkflowRun/ExecutionReceipt, Evidence, AuditEvent, InboxEvent, OutboxEvent and idempotency/lease records with explicit foreign keys and retention.
- Commit an Action state transition and its corresponding outbox event in one database transaction.
- Deduplicate inbound provider events by provider + delivery ID and execution actions by a stable idempotency key bound to Action/argument digest.
- Enforce unique nonce consumption for approvals; do not rely solely on a short-lived process or workflow-run environment.
- Use transaction isolation, optimistic version checks, worker leases and fencing tokens to prevent double dispatch and stale-worker writes.
- Keep local SQLite only for sandbox/fixture tests. It is not the distributed HACP ledger.
- Test duplicate delivery, out-of-order delivery, concurrent claim, worker crash, API timeout after commit, Kestra timeout after dispatch, retry, cancellation, recovery and database restore.
- Verify migration up/down or forward-recovery behavior on a disposable database before accepting the migration.

## 8. P0.4 Policy and GOV-01 acceptance

- HSO remains the policy owner and enforcement point. Kestra and LLMs cannot make policy or approval decisions.
- A0-A3 action classes and S0-S5 authority levels must both be evaluated; never collapse one into the other.
- G0-G5 are evidence maturity gates, a third independent check.
- Unknown capability, missing policy, stale source, absent approval, invalid receipt, expired nonce, mismatched SHA, scope drift and environment mismatch all fail closed.
- GOV-01 is the HSO human approval authority. The HSO HSAR operating contract records GOV-01 acceptance; HSMART is a related platform and does not become an implicit second HSO approver.
- Approval is bound to exact Action ID + Action digest + target + operation + repository/environment + base/head SHA where relevant + scope and argument digests + policy version + CI/evidence digest + expiry + nonce.
- A changed SHA, target, argument, scope, policy or relevant evidence invalidates the approval.
- PolicyDecision must preserve the complete reason chain and return `DENY`, `REQUIRES_APPROVAL`, `BLOCKED_CAPABILITY`, `BLOCKED_POLICY` or `ALLOW` with a deterministic receipt.
- Test allow, deny, wrong authority, A3 hard-deny, missing capability, wrong environment, stale SHA, changed digest, expired approval, replayed nonce and policy-version change.

## 9. P0.5 non-production vertical-slice acceptance

The first slice must prove one real workflow end to end, without production targets:

1. HSO FastAPI accepts a bounded request and creates an immutable Action + Plan in PostgreSQL before dispatch.
2. HSO evaluates PolicyDecision and confirms the required GOV-01 approval; a non-approval sandbox action still passes the same policy engine.
3. HSO submits an exact execution envelope to a private Kestra instance through the HSO adapter.
4. Kestra runs one isolated worker against a disposable workspace with fixed allow-listed capability; no arbitrary shell/import/URL.
5. Worker and Kestra return an ExecutionReceipt tied to Action ID, Plan digest, attempt and input/output digests.
6. HSO CP-07/HACP Verification Engine independently reads back the actual target from outside the worker's self-report and verifies the expected digest and acceptance criteria.
7. HSO persists verification evidence and audit events; only then may HSO transition the Action to `VERIFIED`.
8. HSO may transition to `CLOSED` only after the audit/receipt chain is durably committed and independently verifiable.
9. Replay the same event/action and prove deduplication/no duplicate side effect.
10. Inject a failure at submit, worker execution, receipt delivery, verification and audit commit. Preserve `OUTCOME_UNKNOWN` or blocked/failed state when the outcome cannot be proven.

**The critical rule:** Kestra `SUCCESS` is execution evidence only. LLM self-report is not verification. Only HSO's independent target read-back plus accepted evidence and audit integrity can produce `VERIFIED`. If verification or audit persistence fails, do not close the Action.

## 10. Evidence and implementation status at inspection

### Existing baseline evidence

- Main CP-01..CP-09 contract and deny-by-default S0-S5 policy are present.
- Plan-only DAG compiler, supervised sandbox runtime, local SQLite idempotency ledger, independent file digest read-back and hash-chained JSONL audit are present.
- HSO's accepted HSAR operating contract records GOV-01 acceptance. This is an HSO decision, not an inferred inheritance from HSMART.
- PR #66 exact-head catalog validation passed; Remote MCP live invocation skipped.
- PR #69 exact-head event-ingestion passed; scheduled reconciliation skipped; exact-head catalog validation was not evidenced by the current-head run lookup.
- HACP PR #70 exact-head repository catalog/distribution validation and event-ingestion passed; its Remote MCP live invocation skipped.

### Not implemented / not verified

- HACP FastAPI service/API endpoints.
- PostgreSQL HACP Action Ledger schema/migrations and transactional outbox/inbox.
- Distributed idempotency/worker leases and central nonce-consumption service.
- HACP PolicyDecision service and central GOV-01 approval issuer/adapter.
- Kestra installation, private network and HSO execution adapter.
- Live isolated non-production Kestra worker execution with HSO receipt and verifier.
- Self-hosted Mission Control deployment.

The existing HACP CI runs did not validate the new HACP YAML registry/gates or a six-contract schema suite. P0.2 must add those checks.

## 11. Current disposition

| Item | Status |
|---|---|
| Owner-directed five-step sequence | LOCKED |
| P0.1 read-only baseline inventory | CAPTURED |
| P0.1 integration acceptance | BLOCKED — #66/#69 remain unmerged and without formal reviews; #69 metadata count corrected but exact-head CI is pending; physical HSO PG16 host is not selected; data-authority proposal awaits GOV-01 |
| P0.2 contract freeze | NOT STARTED |
| P0.3 PostgreSQL ledger | NOT STARTED |
| P0.4 policy and GOV-01 adapter | NOT STARTED |
| P0.5 five-tool engineering automation slice | NOT STARTED |
| Main / PR merge authorization | NOT GRANTED BY THIS DOCUMENT |
| Production deployment / autonomy increase | NOT AUTHORIZED |

No production credentials, database migrations, deployment, ruleset, permission, merge or autonomy boundary changed during this reconciliation.


## 12. Mandatory GitHub ↔ Notion documentation synchronization

This is an HSO operating requirement, not an optional project-management preference.

For every material HACP/HSO change — architecture or contract decision, implementation change, policy change, approval disposition, test/CI result, blocker, acceptance transition, deployment or closure — update both systems in the same controlled work package:

1. **GitHub is the engineering source of truth.** Commit versioned architecture, schemas, code, tests, governance files and evidence references on a named branch. Record the exact commit SHA, PR, changed files and relevant CI runs.
2. **Notion is the decision and project-control record.** Update the HACP page and HSO Master Control Center with the decision, current state, acceptance disposition, blockers, next action, exact GitHub commit/PR links and evidence references.
3. **Read back both sides.** Verify that GitHub contains the intended commit and that Notion points to that exact commit and PR. Record the Notion page link/ID and GitHub SHA in the synchronization checkpoint.
4. **Fail closed on documentation drift.** If either write or read-back fails, set `DOCUMENTATION_SYNC=PARTIAL` or `BLOCKED`; do not claim the milestone is closed or VERIFIED.
5. **Preserve history.** Do not overwrite prior acceptance records or silently replace old evidence. Add a dated checkpoint with the new SHA and explain what was superseded.
6. **Protect sensitive material.** Never put credentials, tokens, raw personal data, private plugin instruction bodies, unredacted security evidence or restricted assets in public GitHub or Notion.

Minimum synchronization receipt:
- HACP Action ID or change ID;
- GitHub repository, branch, exact commit SHA and PR;
- Notion HACP page and Master Control Center references;
- changed artifact list;
- CI/test run IDs and exact tested SHA;
- synchronization result and read-back timestamp;
- unresolved drift or limitation.

**Acceptance invariant:** no process without a record; no progress without evidence; no change without history; no closure without audit. A change is not documentation-synchronized merely because a write API returned success; both repositories/pages must be read back and linked to the same exact source revision.


## 13. Historical P0.1 evidence update — 30 November 2026 (superseded by §25)

This checkpoint supersedes the earlier moving-branch status values while preserving sections 2–12 as historical evidence.

### Refs and exact-head review at that historical checkpoint (superseded by §25)

- `main` remains `bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2`; it has not advanced since the #70 base snapshot.
- PR #66 remains OPEN / DRAFT / NOT MERGED at `df8d4b05ed233f3eca332b160ebd08a3f8a1a9d2`. Catalog/distribution run [#46151131993](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46151131993) and Mission Control sync [#46151132014](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46151132014) succeeded. No formal GitHub review is recorded; Remote MCP invocation was skipped. Its route remains fail-closed as `BLOCKED_CAPABILITY`.
- PR #69 remains OPEN / DRAFT / NOT MERGED, stacked on #66. A README count mismatch was corrected in commit `57e57a4e5813fde6020fec4d4e9385136f2d8800`: the index has 331 skill metadata entries across 26 plugin instruction snapshots, while the plugin catalog has 27 identities because ESRO is metadata-only and its private instructions are not in the public snapshot. Exact-head CI for this correction is pending; do not reuse the former #69 run as proof. No formal GitHub review is recorded.
- PR #70's prior documentation head `55cbb54b087e09ddc3631432a5e3cc0db33305fc` remains based on current main. Its exact-head catalog validation [#46350876186](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46350876186) and Mission Control event ingestion [#46350876160](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46350876160) succeeded, but Remote MCP invocation was skipped and Vercel HSO status was failure. These runs do not validate the new decision proposal or HACP runtime. The #70 head will change with this documentation checkpoint and must be revalidated.

### Data-authority decision proposal

- [HSO-HACP-DACD-001 — HACP Data Authority & Cutover Decision](HACP-DATA-AUTHORITY-CUTOVER-DECISION.md) v1.0.0 is PROPOSED / GOV-01 RATIFICATION PENDING.
- The Notion Execution Ledger contains 9 historical records. Their evidence completeness varies; all must be preserved without retroactive HACP status translation.
- The connected Supabase project is PostgreSQL 17.12 in `ap-northeast-1`, not the PostgreSQL 16 operational target. It contains separate Mission Control, migration inventory, Atlas and PRE domains; wholesale migration is explicitly rejected.
- The intended authority split is HSO PG16 canonical ledger; Notion historical archive and human governance; Supabase auxiliary identity/domain/projection services; Kestra execution metadata only.
- The logical target is specified, but the physical PG16 provider/account/region/host/private endpoint is NOT_SELECTED. No existing HSMART CI test is treated as proof of deployed HSO infrastructure.

### P0.1 disposition

| Workstream | Current disposition |
|---|---|
| CP-01..CP-09 and current-main inventory | CAPTURED |
| PR #66 technical inspection | MERGED to main at `ad2fae9a52ada358f633dcf28709a480b2af1eb4`; post-merge catalog validation PASS; Mission Control event-ingestion FAILED because main lacks HSO sync URL/token |
| PR #69 technical inspection | OPEN / NOT MERGED; count fix committed, exact-head catalog validation and GOV-01 disposition pending; base still points to merged #66 head and requires controlled retarget/reconciliation |
| PR #70 current-main reconciliation | OPEN / DRAFT / NOT MERGED; documentation branch remains based on pre-merge main; retarget/reconciliation must wait for #69 integration |
| Notion/Supabase data authority | PROPOSED; GOV-01 ratification pending |
| Physical HSO PostgreSQL 16 location | NOT_SELECTED / BLOCKER |
| P0.1 acceptance | BLOCKED |
| P0.2–P0.5 | NOT STARTED |

No merge, database migration, host provisioning, credentials, deployment or autonomy change is authorized by this checkpoint.


## 20. PR #66 merge execution receipt — 30 November 2026

**Decision:** GOV-01 one-time approval recorded as `HSO-GOV01-PR66-MERGE-20261130-01` in the linked Notion decision page and PR #66 discussion. The decision was bound to repository, PR, base SHA, exact head SHA, 10-file scope and the two specified workflow runs. The DRAFT → READY metadata transition was recorded as the procedural prerequisite. No branch-protection bypass was authorized.

### Exact operation and read-back

- PR: [#66 — HSAR Data Intelligence & Analytics](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/66)
- Approved base: `bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2`
- Approved head: `df8d4b05ed233f3eca332b160ebd08a3f8a1a9d2`
- Merge method: merge commit
- Merge result: [`ad2fae9a52ada358f633dcf28709a480b2af1eb4`](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/commit/ad2fae9a52ada358f633dcf28709a480b2af1eb4)
- GitHub PR read-back: CLOSED / MERGED; `merged=true`.
- Main ref read-back: `refs/heads/main` equals the merge commit exactly.
- Merge commit changes exactly the 10 approved paths. No #69/#70 file, deployment, credential, migration or autonomy operation was included.

### Post-merge CI evidence

| Workflow | Run | Result | Meaning |
|---|---:|---|---|
| Catalog and distribution validation | [#46355874360](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46355874360) | SUCCESS | Catalog/distribution and sandbox validation on merge commit |
| HSO Mission Control synchronization (push) | [#46355874373](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46355874373) | FAILURE | `event-ingestion` failed before delivery: `HSO_GITHUB_WEBHOOK_URL` and `HSO_SYNC_TOKEN` are not configured on main |
| HSO Mission Control synchronization (workflow_run) | [#46355899546](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46355899546) | FAILURE | Same missing publisher configuration; event not delivered |
| HSAR GitHub-to-Notion Sync Pilot | [#46355874344](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46355874344) | CI SUCCESS; live upsert SKIPPED | Isolated contract tests passed; manual dry-run and Notion upsert were SKIPPED and the write gate reported disabled. Not a live Notion sync receipt. |

Scheduled reconciliation and P0 Remote MCP invocation were SKIPPED. The failure is an integration-configuration blocker, not evidence of a failed catalog test. No secret or credential was provisioned or modified to repair it.

### Dependency and HACP disposition

- PR #69 remains OPEN / NOT MERGED with base at #66's original head and head `57e57a4e5813fde6020fec4d4e9385136f2d8800`. It was not retargeted or rebased in this operation.
- PR #70 remains OPEN / DRAFT / NOT MERGED at its documentation branch. It was not retargeted or merged.
- P0.1 remains BLOCKED because #69 and #70 need post-merge reconciliation, the main-branch Mission Control publisher integration is not configured, GOV-01 has not ratified the data-authority proposal, and the physical HSO PostgreSQL 16 host remains NOT_SELECTED.
- P0.2–P0.5 remain NOT STARTED. PR #66 merge does not activate HSAR's live runtime route; it remains `BLOCKED_CAPABILITY`.

No deployment, credential change, database migration, Kestra installation, production action or autonomy expansion occurred.


## 21. P0.1 current-main reconciliation checkpoint — 1 December 2026

This checkpoint supersedes the moving refs and status statements in sections 2–20 without deleting historical evidence.

### Current exact refs

| Object | Exact state | P0.1 interpretation |
|---|---|---|
| HSO main | 2ef1837ab1487b0179aa7984a7a063f1c103da90 | Current read-only baseline |
| PR #66 HSAR Data Intelligence | MERGED; merge commit ad2fae9a52ada358f633dcf28709a480b2af1eb4 | Included in main; does not prove live HSAR invocation |
| PR #78 HSAR-SOM | MERGED; merge commit f981111c4571e2925e20fa71875e030c7275f558; head eebec49c00986da79ac0fa00946045d3a56fb13e | Planning-only resolver integrated; operational acceptance not established |
| PR #69 ESRO | OPEN / NOT MERGED; rebased head 5be5f8bb2708a707e5fb9727157392d1383d1dca, parent current main | One commit ahead of main; mergeable read-back true; no workflow run returned for this new head at inspection |
| PR #70 HACP | OPEN / NOT MERGED; current documentation refresh is stacked on the rebased PR #69 branch | Exact new head and base are recorded by the PR after the ref update; no merge authorization implied |

### PR #69 rebase reconciliation

The ESRO branch is now based on the exact current main commit. The rebase preserved main's intervening HSAR-SOM, Fullstack, plugin-descriptor, Claude marketplace, Obsidian component and architecture-observatory changes. The PR's intended ESRO contribution was reapplied additively:

- ESRO remains plugin identity 28, private Plugin Creator package v0.1.1, with 13 private skill definitions represented by a metadata-only pointer.
- Current catalog and distribution counts are 28; ESRO remains pending canonical Git source, snapshot_only, license not_assessed, and non-installable.
- The ESRO route is declarative and fail-closed; no ESRO host adapter, scanner invocation or live runtime is asserted.
- Current instruction index has 291 enumerated entries and total_skill_records=363; the 13 private ESRO definitions are counted without copying their instruction bodies.
- README, plugin positioning, catalog, distribution, route, instruction pointer and regression expectations were reconciled against current main rather than replacing current main with the older PR snapshot.

A passing run from the previous PR head is not evidence for this rebased head. Exact-head catalog/distribution, tests and Mission Control integration checks must be rerun and read back before technical acceptance. PR #69 remains unmerged and without GOV-01 merge disposition.

### HSAR-SOM governance correction

PR #78 is merged. The stale instruction in docs/hsar/HSAR-SOM-ACCEPTANCE.md that says to keep PR #78 in draft is historical and must be corrected. The governing state is:

- Source integration: MERGED to main.
- Resolver: offline, planning-only.
- Capability evidence and performance assurance: not accepted as operational leadership authority.
- Signed-evidence collection job: SKIPPED in the inspected PR run.
- Live host invocation and cross-component execution: NOT_RUN.
- Execution authorization, approval state and permission state: unchanged and NOT_GRANTED by SOM.

The SOM acceptance document is corrected in this P0.1 stack. A merge is not an operational acceptance decision.

### Responsibility and data-authority reconciliation

HSMART owns the system foundation. HSO/HACP owns the single ecosystem control plane, policy, Action state, accepted routing, execution, verification and closure. PRE/RPEDS owns roadmap lifecycle and milestone progress. HSAR Core owns anatomy, identity, source and capability/evidence knowledge. HSAR-SOM supplies advisory evidence-bound leadership decisions only. WSO owns reusable workflow design. Evaluator Team provides separate independent judgement. Execution engines/workers execute bounded HSO envelopes only. GOV-01 remains the sole HSO human approval authority.

The proposed data split remains HSO-owned PostgreSQL 16 as the canonical ledger for new HACP Actions; Notion as the preserved historical archive and human-governance record; Supabase as auxiliary identity/domain/read-model service; Kestra as execution metadata only. The connected Supabase project's previously inspected PostgreSQL 17.12 instance is not the HSO PostgreSQL 16 target. The physical PG16 provider/account/region/host/private endpoint remains NOT_SELECTED. No database was migrated or changed in this work.

### P0.1 disposition

- **Technical baseline reconciliation:** CAPTURED / RECONCILED against current main and the exact PR dependency stack.
- **PR integration acceptance:** BLOCKED pending exact-head CI and formal technical/GOV-01 review.
- **SOM operational acceptance:** NOT_ACCEPTED; planning-only.
- **Data-authority decision:** PROPOSED; GOV-01 ratification pending.
- **Physical HSO PostgreSQL 16 target:** NOT_SELECTED.
- **P0.1 overall:** BLOCKED until the above non-compensable blockers are resolved.
- **P0.2–P0.5:** NOT STARTED.

No merge, deployment, credential change, database migration, Kestra installation, ruleset change, permission expansion or autonomy increase is included in this checkpoint.


## 22. Exact-head reconciliation and CI evidence — 1 December 2026

This checkpoint supersedes the earlier PR head, dependency and workflow state in section 21. Prior evidence is retained as historical evidence and is not reused for a later SHA.

### Current branch graph

- HSO `main`: `2ef1837ab1487b0179aa7984a7a063f1c103da90`.
- PR #69 base: exact current `main` above; head: `a4bd20b39fd17bba90ae65b680879fb5f22d7292`.
- PR #70 base: exact PR #69 head above; the last inspected head before the latest documentation/contract refresh was `092b026da0ea5300464410ec28ba89f554e2de38`. The most recent documentation refresh is a subsequent commit and must be validated on its own exact head.
- PR #66 remains merged at `ad2fae9a52ada358f633dcf28709a480b2af1eb4`.
- PR #78 remains merged at `f981111c4571e2925e20fa71875e030c7275f558`; SOM operational leadership acceptance remains NOT_ACCEPTED.

The dependency graph is now linear: current main → PR #69 → PR #70. The shared README/catalog history was reapplied additively. Both PRs remain OPEN / NOT MERGED. Mergeable=true is a GitHub mergeability observation, not review acceptance or GOV-01 authorization.

### PR #69 exact-head evidence

| Workflow | Run | Result | Evidence interpretation |
|---|---:|---|---|
| Catalog and distribution validation | [#46672239710](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46672239710) | SUCCESS | Catalog/distribution validation, 260 unit/resolver tests, sandbox capability probe, dependency-ordered execution, audit verification and retry/recovery fault-injection passed |
| HSO Mission Control synchronization | [#46672239791](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46672239791) | SUCCESS | Event-ingestion passed; scheduled reconciliation skipped because this was an event-triggered run |
| HSAR-SOM source attestation and performance evidence | [#46672239808](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46672239808) | PARTIAL | Source/contract validation passed; signed-evidence collection was SKIPPED; this is not signed performance evidence or host invocation |
| Claude Code marketplace validation | [#46672239889](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46672239889) | SUCCESS | Structural marketplace validation only |
| HSO Mission Control app CI | [#46672239898](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46672239898) | FAILURE | Architecture graph freshness, type check and build passed; four browser acceptance tests failed because the expected workspace/3D/fallback/benchmark/mobile UI landmarks were not found. The server auth guard passed. This remains an independent Mission Control observatory acceptance blocker, not evidence of a failed catalog or sandbox ledger test. |

Vercel Mission Control reported SUCCESS and Vercel HSO reported FAILURE for this exact PR #69 head. The P0 Remote MCP specialist invocation job remained SKIPPED. No live ESRO/HSAR skill invocation is claimed.

### PR #70 pre-refresh evidence and revalidation requirement

- HSO Mission Control synchronization [run #46672946003](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46672946003) completed SUCCESS on the pre-refresh head `092b026da0ea5300464410ec28ba89f554e2de38`; the event-ingestion job passed and scheduled reconciliation was skipped as an event-triggered path.
- Vercel Mission Control reported SUCCESS; Vercel HSO reported FAILURE.
- The latest documentation/contract refresh was committed after that run. No exact-head catalog/unit/app/contract CI or live HSAR-SOM invocation result has yet been returned for the refreshed PR #70 head. Do not infer success from PR #69's inherited tests or from the pre-refresh PR #70 head.
- The available CodeRabbit review was bound to the previous PR #70 commit `d29f52bd80adfd0e3156985eaae2b834e5e836dc`, not this current head. It is advisory stale-head evidence, not a formal current-head review.

### Responsibility and SOM interface update

The responsibility matrix now assigns HSO/HACP final Action, policy, accepted route, Plan, dispatch, verification and closure authority; PRE/RPEDS roadmap lifecycle; HSAR core anatomy/evidence intelligence; SOM advisory leadership proposals; WSO reusable workflow design; execution engines bounded execution only; Evaluator Team independent quality judgement; GOV-01 sole human approval.

The proposed [HACP ↔ HSAR-SOM Integration Contract](HACP-HSAR-SOM-INTEGRATION.md) and its schema now reuse the existing HSAR-SOM `decision_receipt` schema. HSO must independently validate signature, audit anchor, task/scope/graph digest, evidence freshness, assurance thresholds and policy compatibility before accepting a proposal into a Plan. SOM's authority constants remain `NOT_GRANTED` / `UNCHANGED`. The new interface is PROPOSED, not an operational capability claim.

The implementation roadmap has been reconciled to one phase system: P0.1/P0.2, then P1 persistent core, P2 SOM, P3 adapters/workers, P4 PBHA/checkpoint/recovery, P5 continuous Hyperloop and P6 multi-host operation. The former overlapping HACP P0.3–P0.5 labels are mapped into P1/P3/P4.

### Current disposition

- **P0.1 technical baseline:** RECONCILED.
- **P0.1 acceptance:** BLOCKED pending formal technical review, exact-head CI for the latest PR #70 refresh, current-head app acceptance disposition, GOV-01 ratification of data authority and named HSO PostgreSQL 16 infrastructure.
- **SOM source integration:** MERGED; operational leadership authority NOT_ACCEPTED.
- **P0.2 contract freeze:** NOT STARTED.
- **P1–P6:** NOT STARTED.
- **Execution, merge, deployment and autonomy expansion:** NOT AUTHORIZED.

No database migration, host provisioning, credential/ruleset change, main merge, production deployment or autonomy change occurred in this checkpoint.


## 23. PR #70 refreshed-head and Notion synchronization — 1 December 2026

This checkpoint records the exact latest PR #70 ref and the cross-system documentation read-back. It supersedes section 22's PR #70 head and keeps the CI boundary explicit.

### Latest exact branch state

- PR #69 head remains `a4bd20b39fd17bba90ae65b680879fb5f22d7292`, base HSO main `2ef1837ab1487b0179aa7984a7a063f1c103da90`, OPEN / DRAFT / NOT MERGED.
- PR #70 latest head at this checkpoint: `4f4a1e2449a691987f5427685e9685c9af243bb7`; base PR #69 head `a4bd20b39fd17bba90ae65b680879fb5f22d7292`, OPEN / DRAFT / NOT MERGED.
- Both dependency edges are exact and linear. Neither PR is authorized to merge by this checkpoint.

### Exact-head PR #70 checks actually observed

For PR #70 head `4f4a1e2449a691987f5427685e9685c9af243bb7`:

- HSO Mission Control synchronization push run [#46673878950](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46673878950): event-ingestion SUCCESS; scheduled reconciliation SKIPPED because it is an event-triggered run.
- HSO Mission Control synchronization pull-request run [#46673898191](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/46673898191): event-ingestion SUCCESS; scheduled reconciliation SKIPPED for the same reason.
- Vercel preview-comments check SUCCESS; CodeRabbit check SKIPPED; Supabase Preview SKIPPED.
- No Catalog/Distribution/unit suite, Mission Control browser/app suite, HACP/SOM contract suite, or HSAR-SOM signed-evidence/live invocation result was returned for this head at the time of inspection. The PR was then kept Draft. These gaps are NOT_RUN, not PASS.

The full CI set must be tied to the eventual exact PR #70 head after its final update. A successful webhook event ingestion does not prove catalog correctness, browser acceptance, SOM operational leadership, database readiness or HACP runtime.

### Notion synchronization receipt

- HACP Architecture & Governance Baseline page was append-updated and read back at [Notion HACP control page](https://app.notion.com/p/42899868397f812580e7d87379760dc0).
- HSO Master Control Center was append-updated and read back at [Notion Master Control Center](https://app.notion.com/p/42299868397f81b3b8a2d4f936f355cb).
- Both pages contain the 1 December checkpoint, current PR dependency graph, exact-head CI boundaries, SOM authority separation, logical data-authority proposal, P0.1 acceptance blockers and single P0.1/P0.2 → P1–P6 phase sequence.
- GitHub remains authoritative for engineering artifacts and SHAs. Notion records decisions and project control; it does not author HACP Action state.
- Documentation sync: READ-BACK CONFIRMED for these two pages. This does not ratify HSO-HACP-DACD-001 or accept P0.1.

### Current disposition

P0.1 technical baseline remains RECONCILED; P0.1 acceptance remains BLOCKED. P0.2 and P1–P6 remain NOT STARTED. The next decision is to establish complete exact-head acceptance for the refreshed PR #70 and resolve the Mission Control browser acceptance issue, then obtain the required technical review and GOV-01 decision. No merge, deployment, credential, migration or autonomy operation is authorized.


## 24. Dependency-branch CI constraint and roadmap read-back correction — 1 December 2026

The previous documentation refresh commit `66d4b95ba9a51260a445eed36a8578b4d89544b4` was created from an earlier tree and reintroduced stale roadmap/data-authority/architecture blobs. This append-only correction restores the intended P1–P6 phase map, the strengthened cutover record, and the latest HACP architecture version. This is a source-history reconciliation, not an acceptance transition.

### PR #70 validation trigger boundary

The current workflow definitions in main establish:
- Catalog/distribution validation is configured for pull requests whose **base branch is main**.
- HSAR-SOM source attestation/contract workflow is also configured for pull requests whose **base branch is main**.
- Mission Control app CI is path-filtered to the Mission Control/architecture graph paths.
- Mission Control event synchronization runs for pull-request opened/synchronize/reopened events regardless of base branch.

PR #70 is intentionally stacked on PR #69, so its base branch is not main. The absence of Catalog and SOM workflow runs for the stacked PR #70 is therefore a workflow-trigger limitation, not a passing result and not evidence of a test failure. PR #69's exact-head catalog/sandbox run and Mission Control app CI remain the evidence for the dependency-base changes. The latest PR #70 event-ingestion runs only prove webhook event ingestion.

A complete PR #70 acceptance set must be captured once its dependency is integrated into main and PR #70 is rebased/retargeted onto that exact main SHA. Do not bypass the sequence by merging PR #70 first or by reusing results from an older head.

### Restored file-version integrity

The latest architecture and roadmap source files are now:
- HACP architecture v1.2.0: Hyperloop as HACP operating mode, one P0.1/P0.2 gate pair, then P1–P6.
- HACP implementation roadmap v1.4.0: same phase numbering, responsibility boundaries and durable recovery requirements.
- HACP data-authority decision v1.0.1: explicit cutover ID/authority epoch/phase, frozen Notion re-export and per-record reconciliation, durable nonce wording.
- HACP P0 reconciliation v1.0.4: exact branch/CI evidence, Notion read-back and current blockers.

The canonical source for these files is the PR #70 branch. Their prior Git blob versions are preserved in Git history; no historical checkpoint is deleted or rewritten.

**Disposition remains unchanged:** P0.1 technical baseline reconciled; P0.1 acceptance BLOCKED; P0.2 and P1–P6 NOT STARTED. Both PRs remain Draft and unmerged.


## 25. PR #70 review hardening and current baseline — 6 December 2026

This append-only checkpoint supersedes the moving refs and current-state assertions in earlier sections. Earlier checkpoints remain historical evidence and are not deleted or rewritten.

### 25.1 Current exact repository state

| Object | Exact state at review-hardening start |
|---|---|
| HSO `main` | `bab0665e817487f68274cb6dc93b15be6bef9440` |
| PR #66 HSAR | CLOSED / MERGED at `ad2fae9a52ada358f633dcf28709a480b2af1eb4` |
| PR #69 ESRO | CLOSED / MERGED; integrated result is represented by current main |
| PR #70 HACP | OPEN / DRAFT / NOT MERGED; base `bab0665e817487f68274cb6dc93b15be6bef9440`; head `6f49183b348cda7ec8dbe5b1286f34eb9f5560c4` |
| HSO PostgreSQL 16 target | NOT_SELECTED / NOT_PROVISIONED |
| HACP runtime / Kestra deployment | NOT_IMPLEMENTED / NOT_CONFIGURED |

The exact PR #70 head above is the source head approved for this review-hardening package. Any resulting commit creates a new head and requires exact-head CI and review revalidation. This documentation work does not merge PR #70.

### 25.2 Review finding dispositions

1. **Architecture phase contradiction — corrected in HACP architecture §15 and roadmap:** F0 now means closure of the locked P0.1–P0.5 sequence. Minimum ledger, policy/approval with durable nonce, and independent verifier remain F0 prerequisites. P1–P6 are subsequent expansion phases.
2. **Final Notion row reconciliation — corrected in data-authority decision §6:** after writes are paused and in-flight work is drained, a complete frozen export and per-record digest comparison is mandatory; changed/new rows must be imported and re-compared before authority switch.
3. **Independent verifier placement — corrected in roadmap and architecture:** the minimum independent HSO target read-back required by P0.5 is inside F0, not deferred to P1/P4. Broader verification assurance remains later hardening.
4. **Pre-dispatch idempotency and lost-receipt recovery — corrected in roadmap:** the Action claim, stable idempotency key and outbox event are committed before dispatch; Kestra execution correlation is persisted before replay; a lost receipt is reconciled by querying the existing execution by stable external correlation key. Ambiguous outcomes become OUTCOME_UNKNOWN and are quarantined; blind resubmission is prohibited.
5. **Stale PR #66/main references — corrected by explicit supersession:** this dated checkpoint records PR #66 as merged and current HSO main at `bab0665e817487f68274cb6dc93b15be6bef9440`. The earlier §13 values are retained only as a historical 30 November snapshot.

### 25.3 Additional cutover safety decisions

- Persist `cutover_id`, `authority_epoch` and `cutover_phase` as durable state. A restart must determine the handoff side from a validated database read-back, never process memory.
- Distinguish GOV-01 ratification of the logical data-authority model from a separate exact-scope approval to execute a specific cutover. Ratification alone does not authorize write freeze, migration or authority switch.
- Require durable nonce consumption and a rehearsed, independently verified recovery path before any cutover operation. Missing or contradictory cutover state fails closed into RECOVERY_REQUIRED.

### 25.4 Exact review and acceptance boundary

The five inline review threads were re-read on the approved source head. The five actionable findings above have corresponding documentation changes in the four files scoped by Action `HACP-F0-PR70-REVIEW-HARDENING-20261206-001`. Advisory cutover-marker and authority-ratification observations are also addressed in the data-authority decision.

This checkpoint is a change record, not an acceptance claim. The resulting PR head must pass applicable exact-head CI and receive a fresh technical review. PR #70 remains OPEN / DRAFT / NOT MERGED; F0/P0.1 remains BLOCKED; P0.2–P0.5 remain NOT STARTED. No database host was provisioned, no data was exported or migrated, no authority was switched, no credentials were changed, and no deployment or autonomy increase occurred.

## 26. Engineering automation stack adoption and P0.5 revision — 6 December 2026

This append-only addendum supersedes the Kestra-primary P0.5 design in §§1 and 9. Earlier content remains historical evidence and is not deleted.

### Decision

- Temporal owns the durable parent HACP Action workflow and its timers, signals, cancellation, replay and Activity orchestration. It does not own HSO business state, policy, approval, verification or closure.
- LangGraph owns bounded cognitive graph execution and returns validated proposals/checkpoints only.
- OpenHands SDK/Agent Server owns bounded software-agent execution in disposable workspaces and returns patch artifacts only. OpenHands Automation Server is not selected as HACP scheduler.
- Dagger owns reproducible engineering build/test/security/SBOM pipelines against immutable input digests.
- Kestra owns federated operational/data/integration child flows only. The initial OSS pilot uses colocated execution; remote worker channels remain blocked until transport encryption and worker identity are proven.
- HSO remains the only Action, PolicyDecision, Approval, canonical state, verification and closure authority. HSO PostgreSQL 16 remains the planned canonical ledger; no physical target is yet selected or provisioned.

### Package contents

The proposal package contains ADR-001, HSAR capability registry, source/license manifest, adapter contracts, JSON schemas, STRIDE threat model and a detailed non-production P0.5 pilot design. All five capabilities remain PROPOSED. Upstream SHAs are source snapshots, not release pins or installation proof; transitive license review, SBOM, vulnerability scan, provenance and exact-head CI remain required.

### Exact baseline and acceptance boundary

- Source base: PR #70 HACP branch head 666f1a92765170e520316fe48dd597ffbe38fa10.
- Main base for the dependency stack: bab0665e817487f68274cb6dc93b15be6bef9440.
- Adoption package branch: feat/hacp-engineering-automation-stack-adoption-001.
- GOV-01 ratification: PENDING until a new Action approval is bound to the final exact head, changed-file set, scope digest, evidence, expiry and one-time nonce.
- P0.1 remains BLOCKED; P0.2–P0.5 remain NOT STARTED. No software is installed, no infrastructure provisioned, no data migrated, no credentials changed, no merge/deployment performed, and no autonomy level increased.
