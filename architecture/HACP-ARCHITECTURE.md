# HSO Autonomous Control Plane (HACP)

**Document ID:** HSO-ARCH-HACP-001  
**Version:** 1.4.0  
**Status:** PROPOSED / ARCHITECTURE-ONLY / NOT-IMPLEMENTED  
**Owner:** HSMART–HSO Architecture  
**Human authority:** GOV-01  
**Canonical repository:** hsaidno-cpu/Hypersystem-Orchestrator  
**Current main baseline at this checkpoint:** bab0665e817487f68274cb6dc93b15be6bef9440 (2026-12-06)

> This document defines an architecture proposal and implementation contract. It does not claim that HACP, Kestra integration, distributed workers, a production API, or autonomous production execution has been deployed.

## 1. Executive decision

HACP is the logical autonomous control plane owned by HSO. It coordinates ecosystem intent, source state, capability eligibility, policy, approvals, plans, workflow execution, integrations, evidence, verification, and recovery.

HACP is not a second orchestrator and does not replace the existing HSO runtime. It is the governed evolution and productionization of the existing CP-01 through CP-09 control-plane model.

**Architecture rule:** one logical control plane, multiple replaceable execution engines, independently governed capabilities, and one auditable lifecycle.

### 1.1 Ownership and authority

1. HSMART owns the system foundation and system-level architecture.
2. HSO owns ecosystem coordination, routing, execution authority, capability eligibility, state transitions, and closure.
3. HACP is an HSO core subsystem, not a separate plugin, product, or competing source of truth.
4. Temporal is the primary durable Action workflow runtime, but has no HSO business-state, policy, GOV-01 approval, capability-identity or final-verification authority. LangGraph, OpenHands, Dagger and Kestra are bounded, replaceable child capabilities.
5. GOV-01 remains the human approval authority for policy-defined consequential actions, including protected repository changes, production releases, permission expansion, ruleset changes, credential activation, and autonomy increases.
6. Mission Control is the self-hosted-by-default operator interface and read model. It is not a policy authority; all commands pass through the HSO API.
7. A catalog record is not a live capability. Activation requires a named adapter, exact scope, least-privilege authorization, a successful capability probe, an invocation receipt, and independent verification.

### 1.2 Canonical system-of-record boundaries

| Domain | Authority | HACP relationship |
|---|---|---|
| HSMART architecture and foundation | HSMART canonical source | HACP conforms to foundation contracts |
| HSO orchestration, policy, state and closure | HSO repository and runtime | HACP is implemented here |
| Plugin implementation | Each plugin's canonical repository | HACP resolves and invokes only verified adapters |
| Model artifacts and datasets | Provider/model source, e.g. Hugging Face | HACP records immutable provenance and evaluation |
| Workflow execution | Kestra or another configured backend | Backend executes only approved envelopes and owns execution metadata only |
| Kestra persistence | Kestra's own database or isolated schema | Execution metadata, logs and scheduler state only; never HSO business state or approval authority |
| Domain data services | Supabase and other named providers | Domain-specific data only; not a second HACP Action Ledger |
| Mission Control deployment | HSO-managed host / VPS / local server | Existing Next.js app packaged as a Docker container; HSO API is the backend |
| Reverse proxy and TLS | Caddy | Front-door routing and HTTPS; no policy authority |
| Secrets | OpenBao candidate | Secret storage only after a separate security and operational review |
| Observability | Prometheus + Grafana candidate | Metrics and operational visibility; no decision authority |
| Operational state | HSO PostgreSQL | Canonical HACP action and lifecycle state |
| Engineering source and CI evidence | GitHub | Notion references exact commits and runs |
| Project decisions, roadmap and evidence index | Notion | Human-readable control and decision layer |
| Operator interface | HSO Mission Control | Read projection and authorized command interface |

No global bidirectional overwrite is allowed. A connected service remains authoritative for its own records. HACP reconciles observations and submits bounded changes through explicit provider adapters.

### 1.3 Canonical operating topology

The ownership and execution chain is deliberately asymmetric:

**HSMART foundation → HSO / HACP control plane → Temporal Action Workflow → bounded specialist and operational engines → execution ecosystem.**

- **HSMART** owns the system foundation, architecture principles and cross-system governance.
- **HSO / HACP** owns policy, decisions, capability eligibility, Action identity, approval state, canonical operational state, verification and closure.
- **Kestra OSS** schedules and executes approved workflow envelopes. It is replaceable and cannot become a second control plane.
- **Execution ecosystem** contains GitHub (repository and CI/CD), Notion (documentation), Supabase (domain data services), Hugging Face (model/inference provider), Codex and isolated workers (bounded engineering execution), Vercel or other hosting targets, Slack (operations interface), and named external APIs.
- **Mission Control** is the self-hosted command centre. It reads projections and submits authorized commands through the HSO API; it never writes directly to canonical records or bypasses policy.

### 1.4 HSO PostgreSQL is the single operational source of truth

The HSO-owned PostgreSQL 16 database is authoritative for the HACP Action Ledger, governance and approval state, capability registry state, policy versions, canonical event sequence, audit ledger and lifecycle status. All HSO-facing status transitions are committed there.

Kestra keeps its own persistence for scheduler, workflow and execution internals. That database is an execution subsystem, not a business system of record: it must not independently decide Action status, GOV-01 approval, capability identity/readiness, verification, or final closure. HSO correlates Kestra execution IDs to immutable HSO Action IDs and validates receipts before updating canonical state.

Supabase remains a named external/domain data service where needed. It must not create a competing HACP Action Ledger or governance-state authority. GitHub remains canonical for code and CI evidence; Notion remains the human-readable decision and project-control layer.

### 1.5 Mission Control is self-hosted by default

Reuse the existing `apps/mission-control` Next.js application. Package it as a Docker container and deploy it on an HSO-managed VPS, local server or later Kubernetes environment. The HSO FastAPI control API is its only command backend. Caddy is the proposed reverse proxy and HTTPS edge. Vercel may remain an optional preview or separate hosting target, but Mission Control operation must not depend on Vercel.

The minimum target stack is Docker, Caddy, the existing Next.js UI, HSO FastAPI, PostgreSQL 16, and Prometheus/Grafana for observability. OpenBao is a candidate secret manager, not a provisioned dependency. Reuse the existing frontend rather than starting a UI rewrite; any framework or deployment changes require a compatibility check and their own acceptance evidence.

## 2. Existing HSO baseline and extension rule

The inspected main baseline already contains these foundations:

| Existing asset | Current responsibility | HACP treatment |
|---|---|---|
| architecture/SUPER-ORCHESTRATOR-CONTROL-PLANE.md | CP-01..CP-09 responsibility contract | Preserve and extend; do not fork |
| tools/plan_hso_workflow.py | Deterministic plan-only DAG compiler | Retain; expose through a versioned service contract later |
| tools/hso_super_orchestrator.py | Fixed allow-list sandbox runtime, policy gate, dispatch, bounded retry, verification, hash-chained audit | Retain as reference executor while extracting stable interfaces |
| catalog/hso-runtime-capabilities.json | Runtime capability allow-list | Evolve as a controlled registry projection |
| catalog/hso-routing-policy.json | Task-type to primary-owner/specialist routing | Keep as versioned routing-policy input |
| governance/hso-execution-policy.json | Deny-by-default action policy | Remains canonical until an approved migration |
| contracts/hso-runtime-workflow.schema.json | Supervised runtime envelope | Version forward compatibly; avoid a parallel workflow contract |
| apps/mission-control | Existing Next.js Mission Control application | Extend as operator console; UI is not a policy engine |
| supabase/migrations | Existing Mission Control and PRE/RPEDS foundations | Reconcile schema before adding HACP tables |

### 2.1 Known gaps to close

The inspected runtime documentation identifies the following boundaries:

- SQLite idempotency state is local to one runner and is not a distributed production store.
- The current executor is serial; it is not a distributed scheduler or worker broker.
- The JSONL hash chain is tamper-evident but not independently signed or stored in immutable external retention.
- The approval verifier is a local control primitive, not a complete central issuer with replay-resistant nonce storage and key rotation.
- Generic plugin invocation, generic multi-server MCP, generic HTTP dispatch, staging, and production adapters are not enabled.
- Sandbox CI proves only the named sandbox adapter; it does not prove universal plugin invocation or production readiness.

HACP closes these gaps incrementally. Existing sandbox evidence must never be promoted to a production claim.

### 2.2 Branch reconciliation constraint

At the inspection point, PR #66 (HSAR Data Intelligence & Analytics) was OPEN / DRAFT against main at head df8d4b05ed233f3eca332b160ebd08a3f8a1a9d2. PR #69 (ESRO) was OPEN / DRAFT and stacked on PR #66 at head a96d42042420ca28b19393365de874598e0b92d4. These branches are not part of the inspected main baseline.

Any HACP implementation touching shared catalog, route, capability, policy, or Mission Control files must first reconcile against the accepted PR stack and refreshed main. This architecture-only PR intentionally avoids those shared runtime files.

## 3. System boundary

### 3.1 HACP owns

- Request intake, normalization, scope and intent records.
- Source reconciliation, source authority, freshness and drift detection.
- Capability discovery, identity, provenance, health and activation eligibility.
- Primary-owner arbitration and bounded specialist selection.
- Deterministic plan compilation, dependency validation and action decomposition.
- Policy decision and enforcement before every side effect.
- GOV-01 approval lifecycle and exact-scope approval binding.
- Workflow submission, cancellation and engine-independent execution receipts.
- Durable shared state, distributed idempotency, leases and event processing.
- Retry classification, dead-letter handling, outcome-unknown quarantine and conditional compensation.
- Independent target read-back and evidence acceptance.
- Audit events, evidence provenance and closure state.
- Mission Control projections, alerts, SLOs, and resource/cost ceilings.

### 3.2 HACP does not own

- Canonical implementation source of child plugins.
- Specialist domain judgment that belongs to a plugin owner.
- Human approval authority or policy self-amendment.
- Provider-owned model behavior or third-party service availability.
- Arbitrary shell execution, unrestricted network egress, dynamic code import, unconstrained agent actions, or automatic policy escalation.
- A replacement for GitHub, Notion, Supabase, Hugging Face, Vercel, Slack, or other source systems.

### 3.3 Logical centralization, physical federation

HACP is centralized in decision authority, state semantics and audit identity, not necessarily in physical execution. Workers may run on a local host, VPS, or isolated compute platform. Every worker and external adapter must return a standard receipt. No worker, specialist, plugin, model provider, or workflow engine can declare an HSO action VERIFIED.

## 4. Target architecture: six planes

The following diagram is a target architecture, not a deployment inventory.

~~~mermaid
flowchart TB
  GOV[GOV-01 / Human Authority] --> MC[Self-hosted HSO Mission Control / Docker]
  MC --> API[HSO FastAPI Control API]
  API --> CORE[HACP Core: Intake, Reconcile, Plan, Route]
  CORE --> PDP[Policy and Approval Gate]
  PDP -->|Allowed and approved| DISP[Execution Dispatcher]
  PDP -->|Denied or pending| HOLD[Blocked and Approval Queue]
  DISP --> KAD[Kestra Adapter]
  DISP --> SAD[Sandbox and Local Adapter]
  DISP --> MAD[MCP, Plugin and API Adapters]
  KAD --> K[Kestra OSS Private Runtime]
  K --> WK[Isolated Worker Pools]
  SAD --> WK
  MAD --> EXT[External Hosts and Services]
  CORE <--> PG[(PostgreSQL: State and Outbox)]
  DISP <--> PG
  WK --> EV[Evidence and Verification]
  EXT --> EV
  EV --> PG
  PG --> AUD[Audit and Evidence Archive]
  API <--> CONN[Connector Gateway]
  CONN <--> SRC[GitHub, Notion, Supabase, HF, Vercel, Slack]
  CORE --> OBS[Observability, Alerting and Cost]
  K --> OBS
  WK --> OBS
~~~

### Plane A — HSO control plane

HACP API, intake, source reconciler, route arbiter, plan compiler, policy gate, approval service, state manager, verification service and audit service live here. This plane owns final HSO state transitions and can stop, quarantine, or revoke an execution.

### Plane B — workflow orchestration

Temporal is the primary durable runtime for the parent HACP Action lifecycle. Workflow code must be deterministic; database, network, model/LLM and child-engine I/O run in Activities. Temporal workflow history is execution metadata, not the canonical Action Ledger. LangGraph, OpenHands, Dagger and Kestra run only as bounded child Activities or executions and return normalized receipts. A local sandbox adapter remains available for deterministic bootstrap and tests.

### Plane C — execution and data

Workers execute bounded workloads in isolated containers or sandboxes. Initial worker pools are separated by trust and task class:

- worker-readonly: catalog inspection, source reconciliation and health checks.
- worker-ci: tests, validators and build checks.
- worker-sandbox-write: disposable artifact generation.
- worker-integration: explicitly named API or MCP integrations.
- worker-model: model inference and evaluation.
- worker-release: disabled until a separate protected-release gate passes.

Workers receive only task-scoped, short-lived credentials and the minimum capability allow-list needed for the assignment.

### Plane D — integration

Provider-neutral adapters connect GitHub, Notion, Supabase, Hugging Face, Codex/isolated workers, Slack, optional Vercel/hosting targets, model inference providers, MCP hosts and future services. Vercel is not a required Mission Control host. Each adapter declares identity, operations, data classification, authentication, scope, rate limit, retry semantics, idempotency behavior, evidence format and verification method.

### Plane E — state, evidence and provenance

HSO-owned PostgreSQL 16 is the canonical durable operational store for Action Ledger, governance state, capability registry, policy versions, canonical audit and lifecycle status. Temporal history, LangGraph checkpoints, OpenHands workspace/conversation state, Dagger cache/artifacts and Kestra persistence remain bounded engine-domain stores and never become a second HSO business source of truth. Supabase remains a domain data service, not the HACP ledger. GitHub remains canonical for code and CI; Notion remains the human-readable decision and project-control layer.

### Plane F — observability and operations

Metrics, traces, logs, audit events, alerts, source freshness, queue health, worker health, latency, retry rate, cost, and SLO state are visible through Mission Control. Alerting is separate from authority; an alert does not itself authorize a mutation.

## 5. Sixteen HACP implementation subsystems

These are implementation modules mapped onto existing HSO CP-01..CP-09 responsibilities. They are not sixteen new plugins or independent decision authorities.

| Subsystem | CP mapping | Responsibility | Required output |
|---|---|---|---|
| HACP Intake | CP-01 | Normalize request, actor, intent, target and scope | Intake record |
| Source Reconciler | CP-02, CP-08 | Reconcile canonical sources and freshness | Source snapshot and drift |
| Capability Registry | CP-02, CP-03 | Identity, provenance, probe, readiness and health | Capability receipt |
| Policy Engine | CP-03, CP-09 | Deterministic allow/deny/approval decision | Policy decision receipt |
| Route Arbiter | CP-04 | Exactly one primary owner plus justified support | Route decision |
| Plan Compiler | CP-05 | Validate dependencies, DAG and acceptance contract | Immutable plan digest |
| State Manager | CP-06 | Durable transitions, leases, idempotency and concurrency | State transition receipt |
| Workflow Adapter | CP-05, CP-06 | Submit/observe/cancel on Kestra or another engine | Engine-neutral execution receipt |
| Worker Broker | CP-05, CP-06 | Assignment, pool policy, concurrency and cancellation | Worker lease |
| Approval Service | CP-09 | GOV-01 exact-scope approval and replay protection | Approval receipt |
| Verification Engine | CP-07 | Independent read-back and acceptance checks | Verification receipt |
| Audit Ledger | CP-09 | Append-only event chain, evidence links and signing | Audit receipt |
| Connector Gateway | CP-02, CP-05, CP-08 | Standardized external adapters | Connector invocation receipt |
| Recovery Manager | CP-06, CP-07, CP-09 | Retry, backoff, DLQ, compensation and quarantine | Recovery decision |
| Observability | CP-09 | Health, SLO, tracing, alerts, cost and queue telemetry | Health snapshot |
| Mission Control | Read model across CP-01..09 | Human operator interface and projections | Operator view |

### 5.1 Deploy modular monolith first

Do not deploy sixteen microservices on day one. Start with:

1. One HACP Core API/process with internal modules and explicit interfaces, reusing the HSO-selected FastAPI + SQLAlchemy + Alembic + PostgreSQL 16 stack.
2. One PostgreSQL database with clear schema and transaction boundaries.
3. One private workflow backend, initially Kestra.
4. A small number of isolated worker pools.
5. The existing Next.js Mission Control application, packaged as a self-hosted Docker container and served through Caddy; all commands go through the HSO FastAPI API.

The inspected repository does not yet establish a production FastAPI service entrypoint. Implementation must reconcile the selected service stack with the current deployable service before creating a second API. Split modules into separate services only when measured scaling, security, release independence or failure-isolation needs justify it.

### 5.2 Self-hosted Mission Control deployment contract

- Reuse `apps/mission-control` (Next.js); do not rewrite the frontend merely to change hosting.
- Build and run the frontend as a pinned Docker image/container on an HSO-managed host.
- Route browser commands to the HSO FastAPI API through Caddy; the browser never receives database credentials, worker secrets or direct provider write tokens.
- Keep HSO PostgreSQL as the only canonical HACP operational store. Mission Control may use read projections, but must not create a parallel action/approval ledger.
- Keep Vercel optional for preview or non-control applications. Loss of Vercel must not stop Mission Control or remove HSO operator access.
- Add Prometheus/Grafana for health, queue, latency and cost visibility. OpenBao is a candidate for secret management and remains NOT_CONFIGURED until reviewed, provisioned and tested.

The self-hosted topology is a target architecture, not a claim that Docker deployment, Caddy, OpenBao, Prometheus or Grafana has been configured.

## 6. Authority, policy and approval

### 6.1 Action classes

| Class | Scope and examples | Default disposition |
|---|---|---|
| A0 — Observe | Inventory, audit, health monitoring, source reconciliation, reporting and plan-only analysis | Automatic; read-only scope only |
| A1 — Reversible | Create a branch or draft PR, update draft documentation, run tests, create disposable artifacts | Automatic only inside a named allow-list, declared scope and tested rollback boundary |
| A2 — Sensitive | Protected merge, production deployment, ruleset changes, credential activation, permission changes and consequential external mutations | Explicit GOV-01 approval bound to the exact Action and target |
| A3 — Critical | Permanent deletion, privilege escalation, irreversible/destructive operations or actions with broad systemic impact | DENY by default; requires specific one-time authorization where policy permits. Hard-deny operations remain non-overridable |

Action classes describe the risk and authorization disposition of an operation. G0-G5 describe evidence-based autonomy maturity; they are orthogonal and must not be treated as one-to-one mappings. The existing HSO S0-S5 authority contract remains in force. An A1 operation is not automatically eligible merely because it is reversible: the stricter S0-S5 rule, repository policy, autonomy gate or target protection wins.

### 6.2 Approval binding

Every approval-required action must bind at least:

- Approval ID and Action ID.
- Requester and approver identity.
- Repository, environment and exact target.
- Operation and capability/adapter identity.
- Base SHA and exact head SHA where code is involved.
- Scope digest and canonical argument digest.
- Policy version and risk/authority class.
- CI/evidence digest where applicable.
- Issued time, expiry, nonce and replay-protection state.

An approval becomes stale if the target SHA, operation, arguments, scope, policy, relevant evidence, or target environment changes. Missing, expired, replayed, ambiguous or mismatched approval must fail closed.

GOV-01 approvals do not authorize unrelated actions or wider scopes. No subsystem can grant itself higher authority.

### 6.3 Policy separation

Policy-as-code may use OPA as a decision point, but HSO remains the policy owner and enforcement point. A positive policy result is necessary, never sufficient: capability readiness, approval, environment protection, data classification and target validation must also pass.

## 7. Event model and durable state

### 7.1 Autonomous operating loop

OBSERVE → RECONCILE → DIAGNOSE → PLAN → POLICY GATE → APPROVE WHEN REQUIRED → EXECUTE → VERIFY → RECORD → LEARN & RECONCILE.

The loop may continue automatically only within its current autonomy gate. It cannot edit policy, waive approval, raise its own gate, or convert missing evidence into success.

### 7.2 Transactional outbox first

The initial event architecture uses a PostgreSQL transactional outbox and inbox:

1. Commit a state transition and outbox event in one transaction.
2. Publish events asynchronously with delivery identity and bounded retries.
3. Consumers deduplicate by provider + event ID or stable idempotency key.
4. Persist consumer effects and inbox receipt atomically.
5. Reconcile source systems to recover missing or delayed webhook notifications.
6. Quarantine poison events and ambiguous outcomes for investigation.

NATS JetStream is an optional later broker when measured throughput, fan-out or independent consumer scaling warrants it. Its at-least-once delivery model still requires idempotent consumers. A message broker does not replace canonical database state.

### 7.3 Canonical entities

- Action: immutable identity, intent, target, scope, requester and policy binding.
- Plan: versioned DAG, dependencies, owner, input/output contracts and plan digest.
- Capability: stable ID, provider, source revision, adapter, permissions, probe and readiness evidence.
- Approval: approver, scope, digest, nonce, expiry, signature and decision.
- WorkflowRun: backend, execution ID, start/end, status, attempt and cancellation state.
- WorkerLease: worker identity, pool, claim, expiry, heartbeat and fencing token.
- Event: event ID, aggregate ID, sequence, type, payload digest, previous hash and timestamp.
- Evidence: source locator, artifact digest, verifier, exact commit/run binding and freshness.
- Recovery: retry eligibility, reason, attempt history, compensation and outcome-unknown state.
- PolicyVersion: immutable policy snapshot and effective range.

### 7.4 Lifecycle distinctions

TECHNICAL_DONE, READY_FOR_GOV01, APPROVED, EXECUTED and VERIFIED are separate states. Additional terminal or blocking states include DENIED, CANCELLED, EXPIRED, BLOCKED_CAPABILITY, BLOCKED_POLICY and OUTCOME_UNKNOWN. An execution success is not acceptance. A successful CI job is not proof of external host activation. Verification is performed by an independent read-back or test, not by the executor's self-report.

## 8. Federated Kestra operational-workflow contract

Kestra is retained as a bounded operational/data/integration child-workflow engine. It is not the parent HACP Action lifecycle engine. Temporal owns the durable parent Action workflow; Kestra is invoked from a declared Temporal Activity when a Plan requires a Kestra-native flow.

### 8.1 Bounded role

Kestra OSS may:
- execute version-pinned declared operational, data and integration child flows;
- schedule or trigger approved operational jobs within its own domain;
- expose execution state, logs and native identifiers;
- coordinate narrowly bounded tasks inside the approved child-flow envelope.

Kestra must not:
- own HACP Action lifecycle or canonical business status;
- determine policy, GOV-01 approval or capability identity/readiness;
- bypass HSO target, scope, credential or environment policy;
- assign VERIFIED or close an HSO Action;
- submit arbitrary user-supplied shell, imports, URLs or dynamic flow definitions.

### 8.2 Adapter boundary

The HSO Kestra adapter is invoked from a Temporal Activity. It translates an exact child-flow request into the Kestra API and returns a normalized receipt. It must pin namespace, flow name and flow revision; persist the stable external correlation and returned execution ID; implement submit, inspect, cancel, timeout and reconciliation; and reject any mismatch against Action, Plan, target, parameter and scope digests.

Temporal is the sole parent-Action retry owner. Kestra child retries must be disabled or tightly bounded to prevent retry multiplication. A lost submit response triggers lookup by the same stable external correlation. If the existing execution cannot be uniquely identified, the parent Action becomes OUTCOME_UNKNOWN and is quarantined.

The normalized receipt binds HSO Action ID, Plan digest, child correlation, flow revision, Kestra execution ID, adapter revision, input/output digests, timing, terminal state, worker identity and evidence references. It is execution evidence only.

### 8.3 OSS security constraint

Do not expose Kestra OSS worker gRPC or internal APIs to an untrusted network. Official OSS worker-controller transport is plaintext and unauthenticated by default; shared basic authentication does not encrypt transport. The initial P0.5 profile therefore uses a colocated single-process/standalone topology. Remote OSS workers remain BLOCKED until encrypted transport, worker identity/authentication and revocation are independently demonstrated.

Do not assume Enterprise-only mTLS, JWT worker identity or granular worker-group features exist in OSS. Network isolation, short-lived scoped credentials, container isolation, egress allow-lists, secret redaction and HSO-side authorization remain mandatory.

Kestra persistence stores Kestra execution metadata only. HSO PostgreSQL remains canonical for Action status, approvals, capability state, verification and closure. Kestra remains NOT_CONFIGURED until the adapter, identity, network profile, security tests and a real child-flow receipt are accepted.

## 9. Integration gateway and capability contract

Every connector declares:

- Connector ID, provider, endpoint identity and source authority.
- Adapter version and immutable source revision.
- Allowed operations and target scope.
- Authentication mode and secret reference.
- Data classification, retention and redaction rules.
- Rate limits, timeout, retry class and idempotency behavior.
- Capability probe and health evidence.
- Invocation receipt and independent verification method.

Generic plugin dispatch remains DENY until an exact named adapter is configured and verified. No fallback adapter may impersonate another plugin's identity. A local package snapshot or a catalog entry is not proof of install, host indexing, invocation or runtime activation.

Hugging Face is an AI capability provider, not a control plane. HACP may discover models, pin revisions, evaluate licenses and provenance, benchmark quality/cost/latency, and invoke approved inference adapters. It does not grant a model provider authority over HSO routing or governance.

## 10. Security, isolation and secrets

Required controls:

- Default deny for unknown actions, adapters, targets and environments.
- No arbitrary shell, dynamic import or unconstrained URL dispatch.
- Container isolation, resource limits, read-only root filesystem where feasible, scoped mounts and network egress allow-list.
- Separate worker pools by trust class; production release workers disabled by default.
- Short-lived credentials retrieved just-in-time from a secret manager; never pass secrets in prompts, workflow payloads, logs, Notion or Git.
- OIDC or equivalent workload identity; rotateable keys and audience-bound tokens.
- Signed approval and execution receipts; nonce uniqueness and replay prevention.
- Input validation, output size limits, content redaction and data classification.
- Immutable or externally anchored audit evidence with retention and independent chain verification.
- Kill switch, worker quarantine, connector revocation and tested recovery procedures.

OpenBao is a candidate for secret management, subject to a separate deployment/security review. It is not a prerequisite to document the architecture and must not be represented as provisioned.

## 11. Reliability, recovery and cost

Required controls include:

- Transactional outbox/inbox and consumer deduplication.
- Distributed idempotency keys bound to action digests.
- Lease fencing tokens, heartbeat and expiry.
- Bounded retries only for explicitly idempotent actions.
- No automatic retry after ambiguous non-idempotent external dispatch.
- Dead-letter queue and operator-visible quarantine.
- Compensation only when the current action created the target and read-back proves it remains unchanged.
- Circuit breakers, rate limits, concurrency ceilings and backpressure.
- Per-workflow, per-provider and per-model cost ceilings.
- Kill switch and controlled pause/resume.
- Tested recovery from worker loss, backend outage, stale approval, replay, partial side effect and outcome-unknown state.

Minimum metrics: intake rate, eligible/blocked actions, policy denies, approval age, queue depth, worker saturation, dispatch latency, retry rate, DLQ count, verification failure, source freshness, SLO attainment and cost by workload/provider.

## 12. Mission Control operating views

Mission Control should expose:

1. Ecosystem overview: verified completion, active work, blockers, critical issues, pending approvals and source freshness.
2. Action queue: Action ID, owner, dependency, risk, policy disposition and next action.
3. Approval center: exact target, digest, scope, expiry and evidence preview.
4. Workflow operations: execution status, worker, attempts, logs, cancel and quarantine.
5. Capability registry: identity, adapter, source revision, probe, permissions, compatibility and lifecycle.
6. Evidence and audit: commit/run binding, digest, verifier, freshness and audit chain.
7. Reliability and cost: SLO, service health, worker capacity, queue and spend.

Mission Control is self-hosted by default and reuses the existing Next.js application. Every command goes through the HSO FastAPI API and policy enforcement. The browser cannot access worker credentials or mutate canonical provider records directly. Vercel is optional and is not part of the control-plane availability path. Caddy is the proposed reverse proxy; Docker is the deployment unit; Prometheus/Grafana provide observability; OpenBao remains a candidate secret manager.

## 13. Deployment topology

### Stage 1 — self-hosted bootstrap

One private host or VPS, HSO FastAPI API, HSO PostgreSQL 16, Kestra OSS and its separate execution database on a private network, isolated sandbox worker, Caddy reverse proxy, and the existing Next.js Mission Control packaged as a Docker container. Add Prometheus/Grafana for observability. OpenBao remains optional until reviewed. This stage is for controlled non-production use only and has no dependency on Vercel.

### Stage 2 — separated execution plane

Move workers into isolated pools and separate control and execution networks. Add workload identity, secret manager, queue limits, per-pool policy and external audit storage.

### Stage 3 — resilient multi-node operation

Add PostgreSQL high availability and backups, event-broker evaluation, worker autoscaling, disaster recovery, chaos tests and measured SLOs. Kubernetes is optional and should be adopted only when justified by multi-node operational requirements.

FLOSS-first means that the selected components and deployment can be self-hosted under OSI-approved licenses. Each component, plugin, model, connector and optional enterprise feature still requires its own license and redistribution review. FLOSS does not mean zero infrastructure or hosting cost.

## 14. Autonomy maturity gates

| Gate | Name | Allowed autonomy | Minimum acceptance |
|---|---|---|---|
| G0 | Observe | Read-only inventory, health, source reconciliation and plan-only | Provenance verified, repeatable reconciliation, zero side effects |
| G1 | Sandbox | Disposable execution, read-back and bounded idempotent retry | Worker isolation, idempotency, recovery and audit tests pass |
| G2 | Bounded engineering | Named repository/branch work inside approved scope | Exact SHA, scope digest, stale-approval rejection, CI and read-back |
| G3 | Governed integration | Named external connectors and approved operations | Least privilege, replay defense, external read-back and audit anchor |
| G4 | Protected release | Specifically approved staging/production release | Exact artifact approval, protected environment, rollback and incident tests |
| G5 | Adaptive operations | Bounded continuous reconciliation and maintenance | Kill switch, resource ceilings, SLO, chaos evidence and human-governed policy |

Gates are sequential evidence thresholds, not feature labels. HACP cannot self-promote to a higher gate. GOV-01 approval is required for changes to autonomy boundaries and consequential gate transitions.

## 15. Implementation roadmap

**Phase model:** F0 closes the five locked P0 acceptance sub-gates. P1–P6 begin only after F0 is accepted. P0.1–P0.5 are the internal acceptance gates of F0, not a second roadmap parallel to P1–P6.

### F0 — Foundation closure (P0.1–P0.5)

- **P0.1 Baseline and compatibility:** reconcile CP-01..CP-09, current main, PR #66/#69/#70 dependencies, source authority, and operational boundaries.
- **P0.2 Contract freeze:** freeze Action, Plan, ExecutionReceipt, State, Approval and PolicyDecision contracts, including canonical digests and negative tests.
- **P0.3 Foundational durable ledger:** establish the minimum HSO PostgreSQL 16 Action Ledger, transactional inbox/outbox, pre-dispatch Action claim, stable idempotency, lease/fencing and durable state transition needed by the first slice.
- **P0.4 Foundational policy and approval:** enforce A0–A3, S0–S5 and G0–G5 as orthogonal dimensions; implement exact-scope GOV-01 approval binding and durable one-time nonce consumption for the first slice.
- **P0.5 Verified non-production slice:** run HSO FastAPI → HSO PostgreSQL/outbox → Temporal Action Workflow → LangGraph → OpenHands disposable workspace → Dagger validation pipeline → Kestra operational child flow → engine-neutral receipts → independent HSO target read-back → PostgreSQL audit/state read-back. The five-tool composition is a non-production, non-merge fixture. The minimum independent verifier is a F0 prerequisite, not deferred to P1.
- **F0 acceptance:** every P0.1–P0.5 gate passes in order with exact-SHA evidence. P0.1 remains BLOCKED and P0.2–P0.5 remain NOT STARTED until their own evidence is accepted.

### P1 — Persistent HACP Core

- Productionize the foundational ledger into the complete durable core: versioned schemas, transaction boundaries, inbox/outbox workers, leases/fencing, retention, recovery, audit and read models.
- Extend concurrency, crash, replay, restore and fault-injection coverage beyond the minimum F0 vertical slice.
- Acceptance: durable lifecycle and evidence remain consistent under tested concurrent execution and recovery.

### P2 — HSAR-SOM Integration

- Integrate HSAR-SOM as an advisory, evidence-bound leadership resolver only.
- Validate signatures, evidence freshness, task/scope/graph digests and policy compatibility before HSO considers a proposal.
- SOM cannot grant permissions, issue approval, dispatch work, alter HSO state or declare VERIFIED.
- Acceptance: stale, unsupported or mismatched recommendations fail closed; HSO retains route and policy authority.

### P3 — Adapters & Workers

- Expand beyond the single F0 Kestra vertical-slice adapter to named GitHub, Notion, Supabase, model-provider, Slack and other justified adapters.
- Isolate worker pools by trust and task class; enforce least privilege, egress policy, resource ceilings, cancellation and quarantine.
- Acceptance: each named operation has a verified adapter identity, exact allow-list, idempotency semantics, invocation receipt and independent read-back.

### P4 — Policy-Based Human Approval & Recovery

- Expand the foundational approval control into a complete policy-based approval and recovery service: signing, key rotation, durable nonce store, expiry, revocation, approval UX, checkpoints and recovery decisions.
- Add stronger independent verification, signed receipts and external immutable audit anchoring.
- Keep GOV-01 as the sole human approval authority; no implicit second approver.
- Acceptance: stale, replayed, altered, expired or widened approvals are rejected and recovery is auditable and bounded.

### P5 — Continuous Hyperloop

- Operate the governed loop: OBSERVE → RECONCILE → DIAGNOSE → PLAN → POLICY GATE → APPROVE WHEN REQUIRED → EXECUTE → VERIFY → RECORD → LEARN.
- Add bounded continuous reconciliation, issue diagnosis, plan generation, DLQ handling, SLOs, pause/stop and cost controls.
- Acceptance: continuous operation remains inside accepted policy, authority, evidence and resource ceilings; uncertainty pauses execution.

### P6 — Multi-host Operations

- Federate approved execution across named hosts and worker pools with host identity, capability attestation, network boundaries and per-host policy.
- Add cross-host scheduling, failover, cost/reliability controls and reconciliation without splitting HSO authority.
- Acceptance: each host is independently enrolled, scoped, observable and revocable; one logical HACP Action Ledger remains canonical.

**Phase invariants:** the minimum Action claim/idempotency, policy/approval, durable nonce and independent verifier required by P0.3–P0.5 are delivered inside F0. Later phases expand and harden those controls; they do not retroactively move F0 acceptance prerequisites.

## 16. First end-to-end vertical slice

The first vertical slice must be deliberately narrow:

1. Read one allow-listed GitHub repository and exact branch/head SHA.
2. Reconcile a single read-only source snapshot and its digest.
3. Create one plan-only Action with one primary owner and explicit acceptance criteria.
4. Evaluate policy and store a policy receipt.
5. Run a named, reversible operation only in an isolated sandbox.
6. Read the target back independently and compare the expected digest.
7. Persist event, state transition, execution receipt, evidence and audit chain.
8. Project a read-only status to Mission Control and a reference to Notion.
9. Re-run the same event to prove inbox deduplication and idempotent no-op.
10. Inject a failure and prove bounded recovery or OUTCOME_UNKNOWN quarantine.

Acceptance requires a reproducible test transcript and exact source commit. A mocked connector is not a live provider integration.

## 17. Architecture decisions

| Decision | Chosen direction | Alternatives considered | Rationale |
|---|---|---|---|
| HACP ownership | HSO core subsystem | Separate orchestrator product | Avoid split authority and duplicate state |
| Primary Action lifecycle engine | Temporal Server + Temporal Python SDK | Kestra as parent Action lifecycle engine | Durable long-running workflow coordination, signals, timers and replay; HSO ledger and policy remain authoritative |
| Service architecture | Modular monolith first | Sixteen microservices | Reduce deployment and operational complexity |
| Durable state | PostgreSQL 16 | Runner-local SQLite | Transactional shared state, leases and outbox |
| Event delivery | PostgreSQL outbox first | Immediate NATS deployment | Avoid premature broker dependency |
| Later event broker | Evaluate NATS JetStream | Kafka or other broker | Add only for measured fan-out/throughput need |
| Policy | HSO-owned policy with optional OPA decision point | Workflow-engine policy | Keep enforcement and source of truth inside HSO |
| Mission Control | Existing Next.js app, self-hosted in Docker; HSO FastAPI API backend | Vercel-hosted control UI or separate authority-bearing dashboard | Keep control access independent of Vercel; reuse current UI and route commands through HSO API |
| HSO operational database | HSO-owned PostgreSQL 16 for Action Ledger, governance, capability and audit state | Kestra DB or Supabase as competing HACP ledger | One canonical business state; engine/domain databases remain bounded to their own concerns |
| Reverse proxy | Caddy | Public exposure of application/worker ports | Central HTTPS edge with private service network |
| Autonomy | G0-G5 gated | Unbounded autonomous agent | Bound effects and preserve GOV-01 |

### Decision status

These are proposed architecture choices for GOV-01 review. They do not constitute production authorization, credential provisioning, deployment approval, or autonomy escalation.

## 18. Explicit non-claims

This document does not claim:
- HACP API or persistent service is implemented.
- Kestra is installed, configured, or integrated.
- Distributed worker pools or leases are live.
- PostgreSQL HACP tables or transactional outbox have been migrated.
- OPA, OpenBao, NATS or Kubernetes have been provisioned.
- GitHub, Notion, Supabase, Slack, Vercel or Hugging Face connectors are fully operational under HACP.
- Universal MCP/plugin invocation is available.
- Production merge/deploy or policy self-modification is enabled.
- Any autonomy gate G0-G5 has passed as a complete HACP gate.

Architecture acceptance requires implementation, tests, invocation receipts, read-back evidence and operational evidence in the target environment.

## 19. Immediate next action

Complete F0 foundation closure in strict P0.1–P0.5 order, including the minimum durable ledger, exact-scope policy/approval controls, and independently verified non-production vertical slice. P1–P6 then expand the persistent core, advisory SOM integration, adapters/workers, policy-based approval and recovery, continuous Hyperloop, and multi-host operation.

**Status at publication:** architecture proposal ready for technical review; implementation, GOV-01 ratification and deployment remain pending.

## 20. Historical P0.1 architecture reconciliation — 1 December 2026 (superseded by §21)

**Disposition:** BASELINE_RECONCILED / INTEGRATION_ACCEPTANCE_BLOCKED. This addendum supersedes moving-reference and dependency statements in earlier sections; historical checkpoints remain preserved.

### 20.1 Current source baseline and dependency stack

- Current HSO main: 2ef1837ab1487b0179aa7984a7a063f1c103da90.
- PR #66 HSAR Data Intelligence & Analytics: CLOSED / MERGED at ad2fae9a52ada358f633dcf28709a480b2af1eb4.
- PR #78 HSAR-SOM: CLOSED / MERGED at f981111c4571e2925e20fa71875e030c7275f558; implementation head eebec49c00986da79ac0fa00946045d3a56fb13e.
- PR #69 ESRO has been rebased onto current main with a single rebase commit 5be5f8bb2708a707e5fb9727157392d1383d1dca. It remains OPEN / NOT MERGED and still requires exact-head validation, review and GOV-01 disposition.
- PR #70 HACP remains a documentation proposal. Its P0.1 refresh is stacked on the rebased #69 head so the shared README and registry dependencies have one explicit order. Neither PR is authorized to merge by this addendum.

### 20.2 HSAR-SOM integration boundary

HSAR-SOM is an evidence-bound **planning and leadership resolver** consumed by HSO/HACP Route Arbiter. It is not a second policy engine, execution broker, approval issuer or state authority. The normative interface is [HACP ↔ HSAR-SOM Integration Contract](HACP-HSAR-SOM-INTEGRATION.md) and [its schema](../contracts/hso-hsar-som-integration.schema.json); the nested decision receipt reuses the current [HSAR-SOM v1.1.0 decision_receipt contract](../contracts/hsar-som.schema.json#/$defs/decision_receipt).

- SOM may propose a primary leader, co-leads and supporting collaboration based on verified capability evidence, task fit, reliability and current context.
- HSO must validate the SOM decision receipt, evidence freshness, graph/task digests, handoff references and compatibility with the canonical route/policy contract before using the proposal in a Plan.
- CAPABILITY_CLAIMED cannot establish verified coverage or leadership eligibility. High/critical work requires the policy-defined performance-validation level.
- SOM's offline resolver does not invoke skills, grant permission, create approval, or change HSO routing policy. A merged SOM package is not proof of live host invocation or operational leadership authority.
- The PR #78 source-attestation workflow's contract-validation job passed, but its signed-evidence collection job was skipped. The HSO Remote MCP invocation and the later Mission Control synchronization attempt were not accepted as live invocation evidence. SOM operational gates therefore remain unaccepted.

### 20.3 Single-authority responsibility model

- **HSMART:** system foundation and cross-system architecture.
- **HSO/HACP:** one ecosystem control plane; owns Action identity, policy enforcement, route acceptance, canonical lifecycle, execution dispatch, verification and closure.
- **PRE/RPEDS:** roadmap lifecycle R0–R9, milestone state, progress evaluation and roadmap acceptance.
- **HSAR Core:** component anatomy, identity, source, capability and evidence knowledge.
- **HSAR-SOM:** advisory, evidence-bound task leadership and collaboration resolution.
- **WSO:** reusable workflow/SOP architecture, not execution authority.
- **Evaluator Team:** independent quality judgement, separate from implementation ownership.
- **Execution engines and workers:** execute only the exact HSO-approved envelope; never own approval or final VERIFIED state.
- **GOV-01:** sole human approval authority for policy-defined consequential actions and autonomy-boundary changes.

No role may silently absorb another role's authority. HACP consumes specialist decisions as inputs, then applies the canonical HSO policy and state machine.

### 20.4 Hyperloop operating-mode contract

The requested Hyperloop Autopilot is an operating mode of HACP, not a new plugin or competing orchestrator. Its lifecycle is:

OBSERVE → RECONCILE → DIAGNOSE → ROUTE → PLAN → POLICY_GATE → APPROVE_WHEN_REQUIRED → EXECUTE → VERIFY → RECORD → LEARN_AND_RECONCILE.

The loop may continue automatically only inside the currently accepted G0–G5 and A0–A3/S0–S5 boundaries. It must pause on missing authority, unavailable capability, stale source or approval, unresolved outcome, verification failure, security policy violation, resource ceiling, or source-of-truth conflict. A valid resumed workflow must continue from a digest-bound checkpoint; it must not replay an ambiguous non-idempotent action.

Hyperloop is not implemented by this documentation update. P0.2–P0.5 remain sequential prerequisites; no new execution permission or autonomy level is granted.

### 20.5 Data-authority and implementation disposition

The proposed logical authority split remains HSO-owned PostgreSQL 16 for new HACP Actions, Notion for preserved historical archive and human governance, Supabase for auxiliary identity/domain/read-model functions, and Kestra for execution metadata. The physical HSO PostgreSQL 16 host remains NOT_SELECTED. GOV-01 ratification of the data-authority proposal remains pending. Existing Notion/Supabase state has not been migrated or modified.

**P0.1 status:** baseline and technical compatibility reconciliation are CAPTURED; integration acceptance remains BLOCKED until GOV-01 reviews the exact PR stack, the data-authority decision is ratified, and the physical PostgreSQL 16 target is identified. P0.2–P0.5 remain NOT STARTED. No merge, deployment, credential change, schema migration or autonomy increase is authorized.


## 21. Current baseline and phase reconciliation — 6 December 2026

This checkpoint supersedes earlier moving refs and phase descriptions while preserving their historical evidence.

### Current exact refs

- HSO `main`: `bab0665e817487f68274cb6dc93b15be6bef9440`.
- PR #66 HSAR: CLOSED / MERGED at `ad2fae9a52ada358f633dcf28709a480b2af1eb4`.
- PR #69 ESRO: CLOSED / MERGED into current main; its integrated result is represented by the current main SHA above.
- PR #70 HACP: OPEN / DRAFT / NOT MERGED; base `bab0665e817487f68274cb6dc93b15be6bef9440`; head `6f49183b348cda7ec8dbe5b1286f34eb9f5560c4` at checkpoint start. Review hardening is a separate documentation-only work package and must be validated on its resulting exact head.
- No HACP production runtime, PostgreSQL 16 host, Kestra deployment or live autonomous operation is claimed.

### Phase authority

F0 = closure of P0.1–P0.5. P1–P6 are the subsequent implementation phases defined in §15. The minimum PostgreSQL Action Ledger, policy/approval foundation and independent verifier remain mandatory F0 acceptance prerequisites. P1 expands the durable core; P4 expands approval/recovery assurance. Neither may be used to defer the minimum F0 controls.

**Disposition:** F0 remains OPEN / NOT ACCEPTED. No P0 gate is promoted by this documentation update.

## 22. Engineering automation stack adoption addendum — 6 December 2026

This addendum is governed by ADR HACP-ENGINEERING-AUTOMATION-STACK-ADOPTION-001 and supersedes conflicting engine-selection and P0.5-topology statements in earlier sections without deleting their historical rationale or checkpoints.

### Responsibility allocation

- HSO/HACP remains the only authority for Action identity, Plan, PolicyDecision, GOV-01 Approval, capability eligibility, canonical lifecycle state, independent verification, audit and closure.
- Temporal is the primary durable parent Action workflow runtime. It coordinates timers, signals, cancellation, replay and Activities. Workflow history is engine metadata, not the HSO Action Ledger.
- LangGraph executes bounded cognitive graphs inside an Activity and returns schema-validated proposals and persistent checkpoints only.
- OpenHands Software Agent SDK/Agent Server performs bounded engineering tasks in disposable isolated workspaces and returns patch artifacts only. OpenHands Automation Server is not selected as HACP scheduler or dispatcher.
- Dagger executes reproducible build, test, security and SBOM pipelines against immutable source and pipeline digests.
- Kestra is retained as a federated operational/data/integration child-workflow engine, normally invoked from a Temporal Activity. It does not own the parent Action lifecycle.

### Revised topology

HSMART foundation → HSO/HACP control plane → HSO PostgreSQL transactional outbox → Temporal Action Workflow → LangGraph/OpenHands/Dagger/Kestra bounded Activities → engine-neutral receipts → HSO CP-07 independent target read-back → HSO PostgreSQL audit/state.

Temporal is the primary lifecycle orchestrator, not a competing business control plane. All external I/O, database access, model calls and child-engine operations occur in Activities. Temporal Activities may be retried; each side-effecting Activity must reconcile by stable external correlation and use the HSO idempotency key before any repeat submission.

### Revised P0.5

P0.5 must prove one disposable non-production engineering task across the five named capabilities: LangGraph proposal, OpenHands patch generation, Dagger reproducible validation, one harmless Kestra operational child flow, and Temporal durable lifecycle orchestration. HSO must independently read back the actual artifact and all associated evidence before it can assign VERIFIED or CLOSED. The detailed protocol and failure matrix are in docs/HACP-P0.5-ENGINEERING-AUTOMATION-PILOT-DESIGN.md.

### Kestra OSS transport constraint

The initial Kestra OSS pilot profile is colocated single-process/standalone execution. Remote/distributed OSS workers remain blocked until encrypted worker-controller transport, worker identity/authentication and revocation are independently demonstrated. Basic authentication alone is not transport encryption; do not assume Enterprise-only mTLS/JWT worker identity or worker-group routing is available in OSS.

### Adoption and acceptance status

The HSAR registry records all five capabilities as PROPOSED. Source repository commit snapshots are for provenance only, not release qualification, installation evidence or production dependency pins. Recursive dependency license review, SBOM, vulnerability scanning, provenance and exact-head CI remain required.

This addendum is PROPOSED / GOV-01 RATIFICATION PENDING. P0.1 remains BLOCKED; P0.2–P0.5 remain NOT STARTED. No runtime was installed, provisioned or activated. No merge, deployment, data migration, credential/permission change, production side effect or autonomy increase is authorized.
