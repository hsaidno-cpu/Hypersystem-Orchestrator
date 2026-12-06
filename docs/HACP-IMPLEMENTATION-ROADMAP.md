# HACP Implementation Roadmap

**Document ID:** HSO-ROADMAP-HACP-001  
**Version:** 1.4.0  
**Status:** PROPOSED / NOT-IMPLEMENTED  
**Parent architecture:** HSO-ARCH-HACP-001  
**Approval authority:** GOV-01

This roadmap translates the target architecture into evidence-gated implementation. It does not authorize a main merge, production deployment, credential activation, production side effects, or autonomy escalation. The sequence prioritizes HSO ownership, canonical state, deterministic policy and exact human approval before autonomous work is expanded.

| Priority | Scope | Acceptance gate |
|---|---|---|
| P0 — HACP core contract and controlled execution | Establish HACP as an HSO core subsystem; reconcile CP-01..CP-09 and PR #66/#69; freeze Action/Plan/Receipt/State contracts; use HSO PostgreSQL 16 as the only Action Ledger and governance-state authority; implement A0-A3 policy evaluation against S0-S5; define GOV-01 approval adapter; integrate FastAPI with a private Kestra adapter | Exact ownership and source-of-truth boundaries; separate Kestra execution database; stale/replayed/widened approval rejected; A0-A3 policy tests pass; one non-production workflow returns a validated execution receipt; no production side effect |
| P1 — Autonomous operating loop | Implement OBSERVE, RECONCILE, DIAGNOSE, PLAN, POLICY GATE, EXECUTE, VERIFY, RECORD, LEARN; add specialist and isolated worker invocation with capability identity, scope and execution receipts; add independent verification and failure classification | One bounded vertical slice completes from discovery to independently VERIFIED closure; no LLM self-attestation; every specialist call has a receipt; ambiguous effects become OUTCOME_UNKNOWN |
| P2 — Self-hosted Mission Control | Reuse `apps/mission-control` Next.js; package and deploy as Docker container on HSO-managed VPS/local host; use HSO FastAPI as backend and Caddy as reverse proxy; expose priorities, status, blockers, approvals, execution history and evidence; add Prometheus/Grafana; evaluate OpenBao separately | Mission Control is usable without Vercel; browser commands pass through HSO API; no browser-held secrets or direct database writes; operator status reconciles with PostgreSQL Action Ledger |
| P3 — Execution ecosystem adapters | Add named adapters one provider at a time for GitHub, Notion, Supabase, Hugging Face, Codex/isolated workers, Slack and external APIs; keep Vercel an optional hosting/deployment target, not Mission Control authority | Each operation has allow-list, source authority, least privilege, provenance, idempotency and independent read-back; no global bidirectional overwrite |
| P4 — Recovery and bounded autonomy | Add reconciliation scheduling, retry/DLQ/quarantine, compensation, kill switch, pause/stop, worker isolation, backup/restore, chaos/load tests, SLOs and cost ceilings; assess G0-G5 with evidence | No silent event loss; retry only idempotent operations; recovery is bounded; kill switch and cost ceilings pass; no self-modifying policy or autonomy escalation |

## Dependency rules

1. P0 is the mandatory contract and safety gate before shared HSO runtime schemas, state, policy, credential, or external-effect changes.
2. HSO PostgreSQL is the canonical HACP operational store. Kestra's internal database remains execution metadata only. Supabase is a domain data service, not a competing Action Ledger.
3. Kestra and workers remain on a private network. HSO policy and approval are evaluated before a workflow is submitted.
4. A1 automation is enabled only for named allow-listed reversible operations after S0-S5, target policy and the relevant G gate are reconciled. Reversibility alone is not authorization.
5. A2 requires GOV-01 approval bound to Action ID, repository/environment/target, operation, exact SHA where applicable, scope digest, evidence digest, expiry and nonce.
6. A3 is deny-by-default. Hard-deny operations remain prohibited even if a generic approval exists; any permitted exception must be one-time and exact-scope.
7. P1 cannot claim VERIFIED without independent target read-back and audit evidence.
8. P2 must use the existing Next.js Mission Control application. Do not rewrite the UI merely to change hosting.
9. P3 adapters are enabled individually; each provider remains authoritative for its own records.
10. P4 does not authorize self-modification, policy relaxation, or automatic promotion to a higher autonomy gate.

## First end-to-end vertical slice

1. Observe one allow-listed GitHub repository at an exact SHA.
2. Reconcile canonical source metadata and calculate a source digest.
3. Diagnose one bounded drift or issue and compile one Action/Plan with dependency and acceptance criteria.
4. Evaluate A0-A3 policy and the existing S0-S5 authority contract; obtain GOV-01 approval if required.
5. Submit one reversible sandbox workflow through the HSO-to-Kestra adapter.
6. Receive and validate a Kestra execution receipt; correlate it to the HSO Action ID and immutable plan digest.
7. Independently read back the target and verify the expected digest.
8. Persist Action state, approval, event, evidence, receipt and hash-chained audit in HSO PostgreSQL.
9. Project read-only status in self-hosted Mission Control.
10. Replay the source event to prove deduplication and inject a fault to prove bounded recovery or OUTCOME_UNKNOWN quarantine.

Acceptance requires a reproducible test transcript, exact commit, workflow execution identifier, independent verification receipt and PostgreSQL read-back. A mocked connector or Kestra green status alone is not a live provider integration or HACP closure.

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
5. **P0.5 — Non-production vertical slice:** HSO FastAPI → private Kestra → isolated worker → execution receipt → HSO independent verification → PostgreSQL state/audit read-back. Kestra SUCCESS and LLM self-report cannot set VERIFIED.

No later sub-gate may start by assuming an earlier gate passed. The sequence does not itself authorize merge, deployment, credential activation or autonomy expansion.


## 10. P0.1 current-main reconciliation — 1 December 2026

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

P0.2 contract freeze, P0.3 PostgreSQL ledger, P0.4 policy/approval service and P0.5 Kestra vertical slice remain NOT STARTED. A later phase cannot bypass a failed P0.1 acceptance gate.
