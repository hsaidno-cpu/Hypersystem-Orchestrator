# ADR HACP-ENGINEERING-AUTOMATION-STACK-ADOPTION-001

**Status:** PROPOSED / GOV-01 RATIFICATION PENDING  
**Date:** 2026-12-06  
**Decision owner:** HSO Architecture  
**Human authority:** GOV-01  
**Parent:** HSO-ARCH-HACP-001  
**Baseline:** PR #70 source head `666f1a92765170e520316fe48dd597ffbe38fa10`  
**Scope:** Architecture, registry, contracts, threat model, source/license pins and revised F0/P0.5 design only

> This ADR is a design decision proposal. It does not install software, fork upstream source, provision infrastructure, activate credentials, migrate data, deploy services, merge code or increase autonomy.

## 1. Context

HACP needs a controlled engineering automation stack able to interpret a bounded Action, execute specialist work, produce reproducible build/test/security evidence, survive restarts and ambiguous outcomes, and return independently verifiable receipts to HSO.

Five upstream projects are in scope:

1. OpenHands — software engineering agent runtime.
2. Temporal — durable workflow execution and Action lifecycle coordination.
3. Dagger — reproducible, programmable build/test/security pipeline execution.
4. LangGraph — stateful cognitive workflow and specialist graph orchestration.
5. Kestra — event-driven, scheduled, data and operational workflow execution.

A naive one-to-one installation would create five overlapping orchestrators. That would be five places to retry, store state, approve actions, and claim success. The resulting distributed ambiguity is precisely what HACP exists to prevent.

The design must preserve the pre-existing HACP boundaries: HSO owns Action identity, policy, exact-scope approvals, capability eligibility, canonical state, independent verification, audit and closure; GOV-01 remains the sole human approval authority; HSO PostgreSQL 16 remains the planned canonical Action Ledger; execution engines own only their execution internals.

## 2. Decision

**Adopt all five projects as bounded, replaceable capability providers behind versioned HACP adapters. Do not adopt them as peer control planes.**

### 2.1 Authority and responsibility map

| Component | Sole assigned responsibility | Explicitly not authoritative for |
|---|---|---|
| HACP / HSO Core | Action identity, Plan and policy, capability eligibility, GOV-01 approval, canonical state, dispatch authorization, independent verification, audit and closure | Upstream engine internals |
| Temporal | Primary durable lifecycle runtime for one HACP Action, timers, signals, cancellation, restart/replay and orchestration of child activities | HSO business state, policy, GOV-01 approval, final verification |
| LangGraph | Cognitive graph inside a bounded Temporal Activity: decomposition, context assembly, specialist routing proposals, parallel analysis and evidence synthesis | Dispatch authority, permission changes, Action state, approval or closure |
| OpenHands SDK / Agent Server | Bounded software-engineering agent execution in a disposable workspace; return proposed patch and agent event transcript | Merge, release, deploy, credential access, arbitrary host access |
| Dagger | Deterministic, content-addressed engineering pipelines: build, lint, tests, policy checks, scanners, SBOM and artifact provenance | Policy decisions, deployment authorization, HSO verification |
| Kestra OSS | Federated operational/data/integration workflows and scheduled/event-driven jobs; may be invoked as a child execution by a Temporal Activity | HACP Action lifecycle, approval, policy, capability identity, final verification |

### 2.2 Lifecycle and execution topology

`HSMART Foundation → HSO/HACP Control Plane → Temporal Action Workflow → bounded Activities and child engines`

The bounded child engines are:
- LangGraph for cognitive graph execution.
- OpenHands for software-agent work.
- Dagger for reproducible engineering pipelines.
- Kestra for explicitly declared operational/data/integration flows.

All child work returns a versioned, correlated execution receipt. HACP validates it, independently reads back the target and decides whether an Action may transition to VERIFIED and CLOSED.

Temporal is the primary lifecycle orchestrator because HACP requires durable long-running execution and external signals. It is not a replacement for the HACP ledger. Temporal history is durable workflow-engine history; PostgreSQL remains the canonical business Action record.

### 2.3 Explicit non-goals

- No five-way orchestration mesh or peer control-plane arrangement.
- No OpenHands Automation Server as HACP scheduler or Action dispatcher. Its scheduling/webhook overlap is deliberately excluded from the first adoption.
- No OpenHands direct-host execution. The SDK/Agent Server must use an ephemeral container or equivalently isolated workspace.
- No LangGraph interrupt treated as GOV-01 approval.
- No Dagger cache or secret handling treated as a substitute for HSO secret authorization, scope checks or secret lifecycle controls.
- No Kestra OSS distributed worker deployment until its worker-controller transport is protected and worker identity is proven.
- No Enterprise-only OpenHands or Kestra feature assumed available under an OSS license.
- No source-code wholesale copy, fork or vendoring in this design phase.
- No production merge, deployment, migration, release or autonomy escalation.

## 3. Why this division

### 3.1 Temporal owns the outer Action lifecycle

The Action workflow has a stable Workflow ID derived from the HSO Action ID and Plan revision. The workflow coordinates phases, waits for approval signals, handles cancellation and reconciles child work after restart. Workflow definitions remain deterministic: network calls, database access, model/LLM calls and all other non-deterministic I/O run in Activities.

Activity retries are potentially repeated execution. Every side-effecting Activity therefore requires a stable HSO idempotency key, an external correlation key and an idempotent target operation. Temporal retries may not be multiplied by unbounded retries in the agent, Dagger, Kestra and connector layers. One retry owner is declared for each operation.

### 3.2 LangGraph owns bounded cognitive graphs

LangGraph provides explicit nodes, edges, branching, subgraphs, checkpoints and resumable graph state. HACP calls a versioned graph as an Activity and validates its output as a proposal. Use a persistent PostgreSQL checkpointer in non-production and production profiles; in-memory-only checkpointing is not acceptable for a restart-recovery claim. Checkpoint state is classified and retained under HSO data policy.

LangGraph may request a human pause. The pause is only a workflow state. GOV-01 approval must be independently recorded in the HACP Approval Ledger and only then signalled to the Temporal workflow.

### 3.3 OpenHands owns the coding agent runtime

Use the canonical OpenHands Software Agent SDK and Agent Server as the backend execution capability. The OpenHands main repository is the Agent Canvas/UI, not the authoritative location for agent backend behavior. The Extensions repository is a read-only source candidate for extension metadata pending per-extension provenance and license review. The Automation repository is not selected for dispatch because Temporal already owns Action lifecycle and Kestra owns federated operations.

Every OpenHands invocation receives a disposable workspace snapshot, exact repository/tree identity, narrowly scoped task, tool allow-list, resource/time budgets and no general HSO or production credentials. It returns a patch/diff, changed-file list, logs/event references and output digests. It cannot merge or deploy.

### 3.4 Dagger owns repeatable engineering execution

Dagger runs a pipeline from an immutable source tree and pinned tool/container images. The result includes pipeline definition digest, input tree digest, module/image digests, test and scan results, SBOM and output artifact digests. Secrets are passed only through approved secret providers and never copied into source files or build artifacts. Dagger's secret safeguards do not authorize access to those secrets.

### 3.5 Kestra owns federated operational flows

Kestra is retained as a useful operational/data workflow engine, but moved from primary HACP runtime to a subordinate/federated role. A Temporal Activity may submit a declared Kestra flow for catalog synchronization, data processing, scheduled maintenance or integration jobs. The HSO adapter records flow revision, namespace, execution ID and correlation key before any replay decision.

Kestra OSS worker-controller gRPC is plaintext and unauthenticated by default; OSS basic authentication does not encrypt that channel. The first P0.5 pilot must use a colocated/single-process topology or a verified encrypted private overlay with worker authentication. If this cannot be evidenced, remote Kestra workers are excluded from the pilot. Do not assume Enterprise mTLS/JWT worker identity or worker-group routing exists in OSS.

## 4. HACP contract impact

The HACP contracts gain these engine-neutral interfaces:

1. `EngineeringAutomationEnvelope`: immutable Action/Plan, target, scope, budget, policy/approval reference, capability identity, idempotency and evidence requirements.
2. `AdapterExecutionHandle`: engine name, stable external correlation, engine-native IDs, adapter version and submitted input digest.
3. `AdapterExecutionReceipt`: Action/Plan correlation, engine/adapter identity, source revision, execution status, attempt, worker identity, input/output digests, timestamps and evidence references.
4. `CapabilityProbeReceipt`: capability version, source pin, security posture, supported operations and probe evidence.
5. `VerificationReceipt`: independent HSO target read-back, accepted predicates, evidence digest and verifier identity.

Adapters are transport translators, not policy decision points. They must reject invalid contracts, preserve scope exactly, support lookup before repeat submission, distinguish terminal failure from unknown outcome, and return evidence references. Engine status alone never sets HSO VERIFIED.

## 5. Capability adoption and source governance

The HSAR capability registry is recorded in `catalog/hsar-engineering-automation-capability-registry.yaml`. It records component ownership, sub-capabilities, allowed operations, denied operations, source pins, CP mapping, maturity state, dependencies, evidence and activation gates.

The source/license manifest is `catalog/hacp-engineering-automation-source-license-manifest.yaml`. Exact upstream commit snapshots are captured for traceability. These snapshots are not claims of a compatible release, validated dependency lock or installed build. A later implementation gate must choose supported release tags, verify signatures/checksums where provided, inspect all transitive dependency licenses, generate an SBOM, run security scans and pin every resolved artifact.

## 6. Revised P0.5 design

The revised F0/P0.5 vertical slice is defined in [HACP P0.5 Engineering Automation Pilot Design](../docs/HACP-P0.5-ENGINEERING-AUTOMATION-PILOT-DESIGN.md).

The target proof is one disposable repository-change task across the entire governed path:

1. HSO creates Action and immutable Plan in PostgreSQL and atomically claims the outbox/idempotency key.
2. HSO evaluates policy and required exact-scope GOV-01 approval before dispatch.
3. Temporal runs the durable Action workflow and persists a stable workflow correlation.
4. A LangGraph graph produces a bounded plan/proposal.
5. OpenHands applies a proposed patch in a disposable workspace.
6. Dagger executes the pinned validation/security/SBOM pipeline.
7. Kestra executes one harmless, bounded operational sidecar flow in the isolated pilot environment.
8. Every adapter returns a correlated receipt.
9. HSO CP-07 independently reads back the artifact and evidence and alone assigns VERIFIED/CLOSED.

The target is non-production and non-merge. It does not prove live production readiness, multi-host operation, agent safety in arbitrary repositories or autonomous release capability.

## 7. Threat model and acceptance

The STRIDE analysis and mandatory controls are in [HACP Engineering Automation Threat Model](../security/HACP-ENGINEERING-AUTOMATION-THREAT-MODEL.md). Adapter schemas and operation boundaries are in [HACP Engineering Automation Adapter Contracts](../contracts/HACP-ENGINEERING-AUTOMATION-ADAPTER-CONTRACTS.md).

Minimum acceptance includes:
- exact upstream pin and reproducible build for each selected runtime;
- dependency/SBOM/license/security review;
- signed or authenticated workload identity and short-lived, audience-bound Action capability tokens;
- denial of merge/deploy/production access to all agent and worker principals;
- sandbox isolation, no ambient credentials and outbound network allow-lists;
- Temporal deterministic replay and Activity idempotency tests;
- LangGraph checkpoint/resume and secret-redaction tests;
- OpenHands workspace escape, tool allow-list and timeout tests;
- Dagger reproducibility, cache and secret-leak tests;
- Kestra worker transport protection tests or a colocated OSS pilot;
- lost request/receipt recovery, duplicate event, stale approval and worker crash tests;
- independent verifier read-back proving artifact digest and HSO PostgreSQL audit/state;
- exact-head CI and GOV-01 approval bound to the complete artifact scope.

Any missing identity, incompatible license, unverified source, unknown side effect, stale evidence, missing verifier, unbounded network route or duplicate-retry risk blocks the pilot.

## 8. Migration and rollout sequence

| Stage | Work | Exit evidence |
|---|---|---|
| A0 — Source assimilation | Read-only source, license, release, dependency, threat and API inventory; compare pinned upstream sources | HSAR source records and reviewed license/SBOM plan |
| A1 — Contract freeze | Versioned envelope, adapter, receipt, capability probe and error/retry semantics | JSON Schema validation and positive/negative contract tests |
| A2 — Runtime adapter pilot | Temporal Python SDK, LangGraph, OpenHands Agent Server and Dagger on non-production isolated workers | Reproducible task transcript and authenticated, idempotent receipts |
| A3 — Kestra federation | Secure colocated OSS or encrypted worker channel; operational child-flow contract | Transport, identity, correlation and no-authority tests |
| A4 — P0.5 end-to-end proof | One end-to-end disposable engineering Action across all five selected capabilities | Independent HSO read-back, durable audit, crash/replay/duplicate tests |
| A5 — Controlled expansion | Add named repository/provider scopes only after individual review and exact approvals | Per-capability acceptance, revocation, cost and failure evidence |

F0 remains strictly sequential. P0.1 acceptance, P0.2 contract freeze, P0.3 persistent ledger and P0.4 policy/approval controls are prerequisites to P0.5. The adoption stages do not bypass those gates.

## 9. Consequences

**Positive**
- Durable long-running Action lifecycle is separated from specialist reasoning and execution.
- Multiple specialist engines can be replaced without changing HACP business-state semantics.
- Engineering tasks produce reproducible, inspectable evidence rather than agent self-report.
- Existing Kestra investment remains recoverable as an operational engine rather than being discarded.
- Each capability has explicit identity, authorization, source and maturity records.

**Costs and risks**
- More adapter and observability work than a single-engine setup.
- Temporal workflow versioning and deterministic replay require disciplined change control.
- Multiple engine databases/checkpoints increase operational and data-retention responsibilities.
- Kestra OSS worker transport is a real design constraint, not a documentation footnote.
- Upstream release/API compatibility and transitive license obligations require continuous review.

## 10. Decision and authority status

**Architecture disposition:** RECOMMENDED / PROPOSED.  
**GOV-01 ratification:** PENDING.  
**Implementation:** NOT STARTED.  
**Installation/provisioning:** NOT AUTHORIZED.  
**Credential activation or permission expansion:** NOT AUTHORIZED.  
**Main merge/deployment/migration:** NOT AUTHORIZED.  
**Autonomy expansion:** NOT AUTHORIZED.

This ADR becomes the accepted architecture only after an explicit GOV-01 decision bound to its exact PR head, base SHA, file scope, scope digest, CI/review evidence, expiry and one-time nonce. Approval of this design does not itself authorize software installation or runtime execution; those require separate Action approvals where policy requires them.

## 11. References

- OpenHands: https://github.com/OpenHands/OpenHands
- OpenHands Software Agent SDK: https://github.com/OpenHands/software-agent-sdk
- OpenHands Automation: https://github.com/OpenHands/automation
- OpenHands Extensions: https://github.com/OpenHands/extensions
- Temporal Server: https://github.com/temporalio/temporal
- Temporal Python SDK: https://github.com/temporalio/sdk-python
- Dagger: https://github.com/dagger/dagger
- LangGraph: https://github.com/langchain-ai/langgraph
- Kestra: https://github.com/kestra-io/kestra
- Temporal Python developer guide: https://docs.temporal.io/develop/python
- Kestra security hardening: https://kestra.io/docs/security-hardening
- Dagger secrets: https://docs.dagger.io/config/secrets/
- LangGraph persistence: https://langchain-ai.github.io/langgraph/concepts/persistence/
