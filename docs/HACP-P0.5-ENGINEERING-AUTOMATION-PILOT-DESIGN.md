# HACP P0.5 — Engineering Automation Non-Production Pilot Design

**Document ID:** HSO-HACP-P0.5-ENG-AUTO-001  
**Version:** 1.0.0  
**Status:** PROPOSED / NOT IMPLEMENTED / GOV-01 RATIFICATION PENDING  
**Parent ADR:** HACP-ENGINEERING-AUTOMATION-STACK-ADOPTION-001  
**F0 prerequisite:** P0.1, P0.2, P0.3 and P0.4 accepted in order

> This is a revised design for P0.5. It does not assert that any engine is installed or that an Action has been executed.

## 1. Objective

Prove one complete, non-production engineering Action through the selected five-tool stack while preserving one HSO control plane and one canonical business ledger.

The pilot must demonstrate durable start/recovery, cognitive planning, bounded code generation, reproducible validation, federated operational workflow, normalized receipts and independent HSO target read-back. The target is a disposable fixture repository and non-merge artifact only.

## 2. Exact P0.5 topology

`HSO FastAPI → HSO PostgreSQL Action Ledger/outbox → Temporal Action Workflow → LangGraph Activity → OpenHands Agent Server/workspace → Dagger validation pipeline → Kestra operational child flow → HSO CP-07 verifier → HSO PostgreSQL audit/state read-back`

The sequence is a logical flow. Temporal coordinates the lifecycle and child activities. LangGraph, OpenHands, Dagger and Kestra do not become peer Action orchestrators. An Action may omit a child engine if the immutable Plan does not require it; this first acceptance fixture deliberately exercises all five.

## 3. Pre-conditions

P0.5 cannot start until:
- P0.1 baseline and dependency reconciliation are accepted on refreshed exact main.
- P0.2 canonical Action, Plan, PolicyDecision, Approval, State and Receipt contracts are frozen and tested.
- P0.3 HSO PostgreSQL 16 Action Ledger, transactional inbox/outbox, idempotency, leases/fencing and migrations are implemented and restore-tested.
- P0.4 A0-A3 + S0-S5 + G0-G5 policy, exact-scope GOV-01 approval, durable nonce consumption and replay defense are implemented and tested.
- Physical HSO PostgreSQL 16 target is selected and its security/backup/restore evidence is accepted.
- Exact upstream source, release, dependency and container pins are qualified; SBOM/license/vulnerability/provenance checks are available.
- Adapter contracts and all negative/abuse tests pass.
- Pilot Action is explicitly approved or formally classified as a no-approval A0/A1 fixture by HSO policy. A generic approval to this ADR is not an execution approval.

## 4. Pilot task and target

Use a generated disposable Git fixture seeded at an immutable commit. The task is intentionally bounded: change one small source file and its test, add no new dependency, and produce a patch candidate. The fixture must be destroyed or retained read-only with evidence after the run.

Target restrictions:
- environment: `fixture` or `non-production`;
- exact source commit and tree digest;
- allow-listed paths only;
- denied paths include workflow definitions, credentials, deployment manifests, release configuration and protected policy files;
- no protected branch, no push to the real HSO repositories, no PR merge and no deployment;
- no production credential, cloud account token, GitHub write token or database owner credential inside any agent workspace;
- network egress denied by default, with only explicitly listed internal endpoints required for the pilot.

## 5. Execution protocol

### Step 1 — Intake and atomic claim

HSO FastAPI validates the request, resolves source/capability identity, compiles immutable Action + Plan, evaluates policy and writes Action, Plan, PolicyDecision, idempotency key and transactional outbox row in one PostgreSQL transaction. The worker cannot dispatch an uncommitted or unleased outbox row.

### Step 2 — Policy and approval gate

HSO evaluates A0-A3, S0-S5 and G0-G5 independently. Where approval is required, GOV-01 approval is bound to exact Action ID, fixture target, operation, base commit, scope digest, Plan/policy/evidence digest, expiry and one-time nonce. Nonce consumption is durable before dispatch. Only HSO may signal an approval event to Temporal after commit.

### Step 3 — Temporal workflow start

The dispatcher starts `hacp-action/{action_id}/{plan_revision}`. A unique stable Workflow ID and Action correlation prevent a second workflow for the same Action revision. HSO persists Workflow ID and confirmed Run ID before replay/retry decisions. A lost start response triggers lookup by Workflow ID; never blind-start a second execution.

Temporal Workflow code remains deterministic. All database, Git, agent, model, Dagger and Kestra I/O is in Activities. Workflow version changes are handled through Temporal versioning mechanisms and exact deployment compatibility checks.

### Step 4 — LangGraph cognitive phase

A versioned graph performs context assembly, bounded task decomposition, plan conformance checks and evidence requirements. It uses a persistent PostgreSQL checkpointer with Action ID + Plan revision as the thread boundary. The graph has no external mutation tools. Output is schema-validated and returned as a proposal. A graph interrupt only pauses the workflow; it does not satisfy GOV-01 approval.

### Step 5 — OpenHands engineering phase

The HSO adapter starts the canonical OpenHands Agent Server/SDK against an ephemeral, isolated workspace created from the exact fixture commit. The agent receives only the approved paths/tools/budget. It returns a patch, changed-path list, event/log references and input/output digests. The adapter rejects path escapes, unexpected binaries, symlinks or undeclared files. No Git write token is supplied to the agent.

### Step 6 — Dagger validation phase

Dagger runs a pinned pipeline against the patch tree digest. The pipeline executes formatting/lint, unit tests, policy checks, secret scanning, dependency/license inspection and SBOM generation as declared by the fixture. The receipt binds source tree, pipeline definition, module/image digests, test/scan results and artifact digest. Caches are trust-partitioned; no untrusted cache can satisfy a trusted check.

### Step 7 — Kestra operational child flow

A Temporal Activity submits one harmless, version-pinned Kestra child flow that packages or indexes the pilot's evidence summary in the isolated test namespace. It has no authority to mutate the HACP Action or approval state. The adapter persists the Kestra external correlation and returned execution ID before polling/retry.

Kestra OSS remote worker gRPC is not exposed across an untrusted network. Use a colocated single-process/standalone profile for the initial pilot. Any distributed OSS worker option requires independently tested encrypted private overlay plus worker authentication and revocation; shared basic authentication alone is not transport encryption. If those controls are not proven, skip remote workers and fail the relevant acceptance criterion rather than improvising.

### Step 8 — Receipt normalization

Each engine adapter emits a schema-valid receipt with Action/Plan IDs, correlation, capability/source/adapter versions, native workflow/execution ID, worker identity, attempt, input/output digests, status and evidence references. HSO rejects stale, unsigned where signature is required, mismatched or incomplete receipts.

### Step 9 — Independent HSO verification

HSO CP-07 independently reads the actual fixture tree and Dagger artifact/evidence from outside the agent/worker execution context. It checks:
- actual target tree digest matches the accepted patch output;
- changed paths exactly match the allow-list;
- Dagger pipeline and test reports correspond to the same source digest;
- security and license checks have no unaccepted blocker;
- Kestra child-flow revision/execution correlation matches the request;
- all receipt identities and Action/Plan digests reconcile;
- nonce, policy version and Action scope remain valid;
- audit/outbox/state records are durable and queryable.

Only the independent HSO verifier may emit a VerificationReceipt. Only HSO PostgreSQL state transition code may assign VERIFIED and later CLOSED.

## 6. Retry, crash and ambiguity rules

- Temporal owns the parent Action retry policy; child-level retry counts are zero or explicitly bounded to avoid multiplication.
- The HSO idempotency key is stable over an Action/Plan operation. A repeated key with a changed payload digest is a hard conflict.
- Before any retry after timeout, inspect the existing Temporal workflow and child engine correlation.
- If a worker completed but its receipt was lost, query its stable correlation and collect the existing receipt. Do not rerun merely because the caller timed out.
- If the target side effect cannot be uniquely proven, set OUTCOME_UNKNOWN, stop dispatch and quarantine for recovery review.
- Cancellation is a request, not proof of rollback. HSO independently verifies whether the side effect happened.
- Never automatically compensate an operation unless its compensation is separately defined, approved, idempotent and verified.

## 7. Failure injection matrix

| Injection | Expected behavior | Pass condition |
|---|---|---|
| API crashes after PostgreSQL commit but before Temporal start | Outbox replay starts one workflow | Exactly one Workflow ID and Action claim |
| Temporal Start response lost | Query by stable Workflow ID | No duplicate workflow |
| Activity worker crashes after external side effect | Activity retries only after reconciliation | One target effect, one normalized outcome |
| LangGraph process restarts | Resume persistent checkpoint | Same Action/Plan thread and schema-valid result |
| OpenHands attempts denied path/tool | Adapter/sandbox blocks it | No forbidden file or process effect; audit event exists |
| OpenHands returns malformed patch | Adapter rejects | No Dagger acceptance or target mutation |
| Dagger pipeline times out | Temporal observes terminal/unknown and reconciles | No unbounded parallel rerun; artifacts bound to input |
| Kestra submit response lost | Query by external correlation | No duplicate flow execution |
| Kestra worker channel is exposed/unprotected | Preflight fails | No remote worker admitted |
| Receipt is forged/replayed/stale | HSO verifier rejects | No VERIFIED transition |
| Approval nonce is replayed or scope changes | HSO policy rejects | No dispatch |
| Verifier cannot read back target | Action remains blocked/OUTCOME_UNKNOWN | No CLOSED transition |

## 8. Acceptance evidence

A P0.5 evidence packet must contain:
- exact main/base SHA, exact pilot code SHA and upstream source pins;
- contract/schema validation output and negative test results;
- Action/Plan/PolicyDecision/outbox read-back;
- GOV-01 approval/nonce proof where required;
- Temporal Workflow ID/Run ID, history reference, replay/restart results and workflow version;
- LangGraph graph/version/checkpoint digest;
- OpenHands workspace identity, exact base commit, patch digest, changed paths and tool-event references;
- Dagger pipeline/source/module/image digests, test and scanner reports, SBOM and artifact digest;
- Kestra flow revision, execution ID, worker profile and transport security evidence;
- normalized adapter receipts and correlation reconciliation;
- independent HSO VerificationReceipt, PostgreSQL state/audit read-back and failure-injection results;
- exact-head CI results, review disposition and Notion read-back reference.

## 9. Hard stop conditions

P0.5 fails closed if any of the following occurs:
- an engine attempts to own or alter HSO policy/approval/Action state;
- any runtime is built from an unpinned source or unresolved dependency;
- license/security provenance is unknown or incompatible;
- agent workspace can access host credentials, protected paths or unrestricted network;
- Kestra remote worker transport/identity is unproven;
- retries can multiply or duplicate side effects;
- source, input, output, receipt or target digest does not reconcile;
- independent verifier or durable audit read-back is unavailable;
- a required GOV-01 approval is missing, stale, replayed, widened or bound to a different SHA/scope.

## 10. Current disposition

- Revised P0.5 design: PROPOSED.
- P0.1 baseline acceptance: BLOCKED pending existing HACP dependency/review/data-authority requirements.
- P0.2 contract freeze: NOT STARTED.
- P0.3 HSO PostgreSQL ledger: NOT STARTED.
- P0.4 policy/approval foundation: NOT STARTED.
- P0.5 runtime pilot: NOT STARTED.
- All five upstream integrations: NOT INSTALLED / NOT CONFIGURED / NOT VERIFIED.
- Production writes, merge, deployment, migration, credentials and autonomy expansion: NOT AUTHORIZED.
