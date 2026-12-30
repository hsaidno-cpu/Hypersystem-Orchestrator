# SYSDEV–HSO/HACP Co-Development Architecture Baseline

**Document ID:** HSO-ARCH-SYSDEV-HACP-001  
**Version:** 1.0.0  
**Disposition:** NORMATIVE ARCHITECTURE BASELINE — GOV-01 INSTRUCTION-BOUND  
**Repository adoption:** Review/merge pending in this feature branch; this document does not claim runtime implementation or acceptance.  
**Human authority:** GOV-01  
**Owner:** HSMART–HSO Architecture  
**Companion implementation plan:** `docs/SYSDEV-HSO-HACP-IMPLEMENTATION-WORKPACKAGES.md` in this repository and `docs/sysdev/SYSDEV-HSO-EXECUTION-WORKPACKAGES.md` in BIM-SALABIM.

## 1. Purpose and governing principle

This baseline defines the relationship between SYSDEV engineering intelligence and HSO/HACP execution authority across the HSMART–HSO ecosystem.

> **Develop in parallel, execute through HSO, verify independently.**

The responsibility boundary is deliberate:

- **SYSDEV determines what must be engineered and how engineering work is decomposed, prepared, tested and evidenced.**
- **HSO/HACP determines whether a proposed Action is valid and authorized, records its canonical lifecycle, controls dispatch and workers, reconciles outcomes, and decides whether evidence is sufficient for verification and closure.**
- **GOV-01 remains the sole human approval authority for policy-defined consequential operations.**
- **HSMART remains the canonical owner of ecosystem foundation, architecture principles and cross-system governance contracts.**
- **Each target repository remains authoritative for its own source, schemas, tests, releases and CI evidence.**

SYSDEV is not a second master orchestrator. HACP is not a replacement for SYSDEV engineering intelligence. Neither may absorb the other's authority.

This directive authorizes the architecture and workpackage definition in scope. It does not imply that an HACP milestone has passed, that an adapter is deployed, or that a capability is VERIFIED/HOST_VERIFIED.

## 2. Canonical ownership model

| Domain | Canonical owner | SYSDEV relationship |
|---|---|---|
| Ecosystem foundation, architecture principles and cross-system governance | HSMART | SYSDEV analyzes and implements bounded changes against HSMART-owned contracts; it cannot redefine them by unilateral action. |
| Ecosystem orchestration, Action authority, policy, approval record, canonical state, verification and capability eligibility | HSO/HACP | Sole control plane and Action authority. Receives SYSDEV proposals and controls all governed external execution. |
| Engineering context, requirement decomposition, workpackage compilation, engineering sandbox design, regression intelligence and evidence preparation | BIM-SALABIM SYSDEV | Shared engineering capability for approved HSMART, HSO, BIM-SALABIM and other explicitly enrolled repository targets. |
| Repository source, branches, commits, pull requests, workflow runs and CI checks | The target Git repository/provider | SYSDEV observes or prepares changes against immutable target identities; HSO governs external operations. |
| Provider connection and provider-specific tool invocation | HSO adapter and its selected provider binding | SYSDEV consumes semantic HSO capability operations, never raw provider tool slugs or credentials. |
| Human approval and material governance decisions | GOV-01 | SYSDEV may prepare decision/evidence packages; it cannot approve itself. |
| Knowledge and evidence presentation | Approved knowledge/workbench systems | Projection and navigation only; not a competing HSO Action Ledger or approval database. |

### 2.1 SYSDEV is an ecosystem engineering capability, not only a BIM-SALABIM consumer

SYSDEV may assist development, maintenance, reconciliation, migration, testing and verification preparation across the HSMART–HSO ecosystem. Target scope is explicit per Action:

1. **HSMART:** architecture, foundation and governance-contract work. SYSDEV may analyze and prepare bounded changes; HSMART remains the source authority for those artifacts.
2. **HSO:** control-plane, HACP, adapter, registry, Action and verification engineering. SYSDEV may implement bounded work only through HSO-authorized execution.
3. **BIM-SALABIM:** SYSDEV itself, BIM product architecture, domain capabilities and their tests.
4. **Other repositories:** only after the repository is explicitly enrolled with owner, operation, permission and provenance boundaries.

Cross-repository engineering does not transfer repository ownership. A multi-repository workpackage carries a separate base/head revision, scope digest and evidence set for every repository.

## 3. Normative architecture

### 3.1 Logical topology

```text
SYSDEV Engineering Intelligence
  ├─ Project / Repository Context
  ├─ Requirement / Workpackage Proposal
  ├─ Engineering Plan / Local Test Plan
  └─ Evidence Package Proposal
              |
              v
HSO Capability Contract + HACP Action Contract
              |
              v
HSO Policy / Authorization / GOV-01 binding
              |
              v
HSO Canonical Action Ledger
              |
              v
Transactional Inbox / Outbox + Idempotent Dispatch
              |
              v
Leased and Fenced HSO Worker
              |
              +-------------------------------+
              |                               |
              v                               v
HSO Engineering Adapter              HSO Provider Adapter
              |                               |
              v                               v
SYSDEV isolated execution            Replaceable provider binding
sandbox / approved engine             (Composio is one binding)
              |                               |
              +---------------+---------------+
                              |
                              v
                 Execution receipt + artifacts
                              |
                              v
                 HSO independent target read-back
                              |
                              v
                   HSO Verification Engine
                              |
                              v
                 SYSDEV evidence/review workbench
                              |
                              v
                GOV-01 review / governance decision
                              |
                              v
                 HSO Capability Registry, if eligible
```

The diagram shows authority and evidence flow, not a claim that all components are currently deployed.

### 3.2 Composio is a provider binding layer

The provider-facing boundary is:

```text
SYSDEV
  -> HSO Capability Contract
  -> HSO Provider Adapter
  -> Provider Binding (Composio or replacement)
  -> External Provider
```

The HSO Capability Contract defines semantic operation IDs, target constraints, input/output semantics, authorization requirements, evidence requirements and version compatibility. The HSO adapter implements that contract. Composio only maps approved semantic operations to provider toolkits, connection references and provider-specific arguments.

Therefore:

- Composio is not the capability contract, HSO adapter, Action Ledger, workflow orchestrator, policy engine, approval authority or verification authority.
- SYSDEV must not depend on Composio tool slugs, Composio account IDs, OAuth tokens or provider-specific payload shapes.
- Tool slug, toolkit/schema version, account/connection reference and provider argument mapping are HSO-controlled binding configuration, not caller-supplied Action authority.
- Replacing Composio must not require changes to SYSDEV workpackage semantics, HSO business contracts or HSMART architecture.
- A provider response is an observation. HSO must independently read back the target before accepting evidence.
- Composio is not presumed to be the HSO worker runtime. Engineering execution and provider integration are distinct adapter paths.

Reuse the existing HACP envelope and receipt contracts. Do not add Composio-specific root properties to their closed schemas, and do not create a parallel Action/receipt contract family.

### 3.3 Parallel development versus governed execution

Three classes of work are distinguished:

| Work class | May progress before HSO runtime is complete? | Required boundary |
|---|---|---|
| Local, read-only context analysis and deterministic workpackage compilation | Yes | Immutable source snapshot, local provenance and explicit NOT_RUN/NOT_VERIFIED states. |
| Local fixture builds, tests, synthetic receipts and sandbox design | Yes | Isolated fixtures; no production secrets, uncontrolled network or external side effects. Synthetic evidence is never promoted as real provider evidence. |
| External or shared side effects (repository writes, PR operations, provider writes, synchronization, deployment, permission changes) | No | HSO/HACP Action, authorization, canonical ledger, dispatch/worker controls, receipt and verification appropriate to risk. |

SYSDEV may therefore develop in parallel while HSO closes its foundation. The gate controls activation of a work class, not whether safe engineering intelligence can be built.

## 4. HSO/HACP dependency layers

These six conceptual layers are dependency boundaries, not six databases, agents or orchestrators.

| Layer | Responsibility | Canonical HSO prerequisite |
|---|---|---|
| **H0 — Contract and authority** | Immutable Action/Plan, target, operation, exact source revision, scope and argument digests, policy reference, deadline, evidence requirements, approval/nonce references. | Existing HACP Action/Plan/Approval/PolicyDecision/Receipt contracts and exact-scope GOV-01 binding. |
| **H1 — Policy and decision** | Deny-by-default authorization preflight, risk/authority/evidence-gate evaluation, capability allowlist and revocation checks. | HSO Policy/Decision Engine; A0–A3, S0–S5 and G0–G5 remain orthogonal dimensions. |
| **H2 — Canonical state** | Durable Action identity, transitions, approvals, attempts, events, receipts, evidence and closure. | One HSO PostgreSQL Action Ledger; no SYSDEV or provider-side ledger substitute. |
| **H3 — Reliable dispatch** | Atomic Action claim plus transactional outbox, inbox deduplication, stable idempotency and correlation. | HSO-owned transaction boundary; a dispatch occurs only after durable commit. |
| **H4 — Controlled worker** | Lease/fencing, isolation, deadlines, bounded retries, cancellation, reconciliation and quarantine. | HSO dispatcher and worker controls; one retry owner; ambiguous outcomes become OUTCOME_UNKNOWN/QUARANTINED. |
| **H5 — Evidence and verification** | Receipt validation, artifact/source digests, independent target read-back and canonical verification/closure. | HSO Verification Engine and canonical Action state. No worker, SYSDEV engine, provider or LLM self-assigns VERIFIED. |

### 4.1 Relationship to the existing HACP F0/P0 roadmap

The established HACP sequence remains canonical and must not be reordered by this baseline:

| Existing HACP sub-gate | Existing responsibility | Layers principally served |
|---|---|---|
| **P0.1** | Baseline and dependency reconciliation | H0, H1 |
| **P0.2** | Canonical Action/Plan/ExecutionReceipt/State/Approval/PolicyDecision contract freeze and negative validation | H0, H1, H5 |
| **P0.3** | HSO PostgreSQL 16 Action Ledger, transactional inbox/outbox, idempotency, worker leases/fencing and durable transitions | H2, H3, H4 |
| **P0.4** | A0–A3, S0–S5, G0–G5 policy/authority/evidence evaluation; exact-scope GOV-01 approval and durable nonce replay protection | H0, H1, H2 |
| **P0.5** | Private non-production end-to-end engineering automation slice, receipt, independent HSO verification and PostgreSQL read-back | H3, H4, H5 |

The P0.1–P0.5 sequence remains sequential for HACP acceptance. Safe local SYSDEV development can run in parallel, but no later external execution gate may be treated as passed because a SYSDEV fixture or documentation test passed.

### 4.2 Cross-system execution readiness gates

To avoid overloading HACP's existing **G0–G5 evidence-maturity axis**, this companion architecture names the integration-readiness gates **XR0–XR5**. XR gates do not redefine A0–A3, S0–S5, G0–G5 or HACP P0.1–P0.5.

| Gate | Meaning | Minimum acceptance |
|---|---|---|
| **XR0 — Contract-ready** | Contract and authority are usable. | P0.1/P0.2 accepted for the scoped operation; immutable target/scope and version compatibility validated. |
| **XR1 — Ledger-ready** | Canonical Action state is durable. | P0.3 ledger transition, audit and transactional behavior pass exact-head tests. |
| **XR2 — Dispatch-ready** | Dispatch cannot create untracked or duplicate work. | Inbox/outbox, pre-dispatch claim, idempotency, correlation, nonce/replay controls and negative tests pass. |
| **XR3 — Worker-ready** | Work is isolated and recoverable. | Lease/fencing, timeout, bounded retry, cancel, stale-worker denial and OUTCOME_UNKNOWN quarantine pass. |
| **XR4 — Verification-ready** | Actual target state is independently proven. | Receipt and artifact digests validate; independent target read-back matches the authorized target and revision. |
| **XR5 — Capability-eligible** | Capability may be considered for registry lifecycle promotion. | XR0–XR4, required host invocation evidence, security/rights review and separate GOV-01 review/approval records satisfy the capability-specific contract. |

A gate is scoped to a named capability and target. It is not a global assertion that all HSO operations are ready.

## 5. SYSDEV capability priorities and HSO dependencies

The six SYSDEV capability groups retain their priority order. The table describes dependency, not a reason to postpone safe local development.

| SYSDEV priority | Engineering responsibility | Parallel work permitted | HSO dependency before external/shared execution |
|---|---|---|---|
| **1. Intelligent Project & Repository Context Compiler** | Repository identity, source manifests, architecture maps, dependency graph, history, change impact and provenance. | Local/read-only analysis on immutable snapshots. | XR0 for HSO-authorized external source acquisition; XR4 before remote observations are treated as verified evidence. |
| **2. Requirement-to-Workpackage Compiler** | Source-linked requirements, dependency graphs, bounded WP, acceptance criteria, risk and evidence plan. | Proposal generation using local context and existing SYSDEV contracts. | H0/H1 and XR0 before a proposal becomes an authorized HSO Action. |
| **3. Adaptive Engineering Execution Sandbox** | Reproducible build/test/patch environments, resource isolation, execution plans and recovery. | Local fixture/synthetic execution with no external mutation. | XR0–XR3 for HSO-dispatched work; target-specific GOV-01 authorization when required. |
| **4. Adaptive Verification & Regression Engine** | Regression, negative/property/compatibility tests, fault injection, test oracles and artifact evidence. | Test harnesses, local regression and synthetic-receipt validation. | XR4 for HSO verification of externally executed work; HSO owns canonical VERIFIED state. |
| **5. Engineering Evidence & Review Workbench** | Evidence graph, receipt display, CI/source provenance, review package and residual-risk presentation. | Read-only UI/projections and local evidence-package construction. | H2/H5-backed read models; GOV-01 review and approval remain separate canonical decisions. |
| **6. Event-Driven Engineering Synchronization** | Cross-repository and cross-system event reconciliation, drift detection and controlled synchronization. | Schema design, fixtures and consumer simulations. | Stable H2/H3 inbox/outbox and event identity/replay controls; broader synchronization follows HACP P1 hardening. |

## 6. Lifecycle and evidence authority

Capability maturity remains explicitly separated:

```text
DISCOVERED -> IMPLEMENTED -> TESTED -> VERIFIED -> HOST_VERIFIED
```

- SYSDEV may propose or report DISCOVERED, IMPLEMENTED and TESTED with source-linked evidence.
- HSO Verification Engine assigns the canonical VERIFIED state after independent evidence and target read-back.
- HOST_VERIFIED requires named-host invocation evidence for the specific host, version, identity, target and operation.
- HSO Capability Registry controls capability eligibility and registration.
- GOV-01 review and GOV-01 approval are distinct records, even when the same authority performs both.
- A merged PR, green CI, schema-valid profile, generated report, mock adapter or synthetic receipt does not prove runtime/host acceptance.

### 6.1 Minimum evidence binding

Every implementation or external Action must preserve, as applicable:

1. Repository identity, default/target ref, object format and exact base/head commit per repository.
2. Action ID, Plan ID/revision/digest, target, operation and argument digest.
3. Scope digest and changed-path allow/deny set.
4. Capability ID/version and adapter/binding version.
5. Policy decision, risk class, authority level, evidence gate and GOV-01 approval reference/nonce consumption where required.
6. Per-file Git blob IDs, source manifests and generated artifact SHA-256 digests.
7. Exact-head CI workflow/run/job identity, conclusion, logs and artifact references.
8. Worker identity, lease/fencing epoch, attempt, correlation and provider-native execution identifiers.
9. HACP receipt, independent target read-back and HSO verification result.
10. GOV-01 review and approval records, residual risks, recovery/rollback evidence and final disposition.

**Revision identity is repository-specific.** HSO/HSMART currently expose 40-hex Git object IDs; BIM-SALABIM uses the SHA-256 Git object format and 64-hex object IDs. Do not hardcode a 40-character SHA validator across the federation. Store and validate the declared repository object format and exact identifier.

## 7. North Star and operational measures

The primary success metric is:

```text
Time to Verified External Capability
```

It measures the time from a valid engineering/capability request to a bounded provider operation whose receipt, exact target identity and independent read-back are verified by HSO.

Supporting measures:

- Time to Context
- Time to Workpackage
- Time to Authorized Action
- Time to Execution
- Time to Verified Result
- Evidence Completeness
- Safe Recovery Rate
- Capability-specific failure and quarantine rate
- Provider cost and quota per verified capability

Connected-app count, tool count, skill count, raw Action count and CI pass count are activity measures, not success measures.

## 8. Non-negotiable invariants

1. One HSO/HACP master control plane and one canonical HSO Action Ledger.
2. No SYSDEV local ledger, scheduler or approval mechanism may claim global authority.
3. Develop in parallel; external/shared execution flows through HSO; verification is independent.
4. SYSDEV is a shared engineering capability across explicitly enrolled HSMART–HSO ecosystem repositories.
5. Repository owners retain source authority and repository-specific governance.
6. Provider bindings are replaceable. Composio is not the HSO Capability Contract.
7. No credential/token in source code, SYSDEV payloads, Action envelopes, receipts, evidence or logs.
8. No blind retry; reconcile first. Ambiguous outcomes are quarantined.
9. Exact-SHA CI and evidence are mandatory for acceptance; evidence from another SHA is stale.
10. No automatic promotion from CANDIDATE/TESTED to VERIFIED/HOST_VERIFIED.
11. No merge, deploy, credential, permission, ruleset or autonomy change is implied by this architecture baseline.
12. Preserve failed, rejected, deferred, incomplete and inconclusive evidence. No silent discard.

## 9. Canonical source pins at baseline creation

These are inspection pins for the workpackage planning change, not permanent pins for future implementation:

| Repository | Exact `main` baseline | Observed object ID format |
|---|---|---|
| `hsaidno-cpu/Hypersystem-Orchestrator` | `4917b69e676b29a1d5b4d81a847183243232d328` | Git SHA-1 / 40 hex |
| `hsaidno-cpu/HSMART` | `44a87562ae071fdbd419669ba05bcaa45df34c82` | Git SHA-1 / 40 hex |
| `hsaidno-cpu/BIM-SALABIM` | `6073f8b8e19fe60c149a581403e5f3ade38e4d11b3a920ab571697a755e696ca` | Git SHA-256 / 64 hex |

Refresh every pin before implementation. An exact SHA in this table is not authorization to mutate that revision.

## 10. Canonical references and precedence

This companion baseline extends, and does not replace, the following canonical assets:

- HSO: `architecture/HACP-ARCHITECTURE.md`
- HSO: `docs/HACP-IMPLEMENTATION-ROADMAP.md` (F0/P0.1–P0.5 sequence)
- HSO: `contracts/HACP-ENGINEERING-AUTOMATION-ADAPTER-CONTRACTS.md`
- HSO: `contracts/schemas/hacp-engineering-automation-envelope.schema.json`
- HSO: `contracts/schemas/hacp-engineering-automation-receipt.schema.json`
- BIM-SALABIM: `docs/orchestrator/sysdev-plugin-architecture.md`
- BIM-SALABIM: `docs/sysdev/aedc-spec.md`
- BIM-SALABIM: `docs/sysdev/mrep-profile-spec.md`
- BIM-SALABIM: `tools/sysdev/contracts/README.md` and its existing nine canonical envelopes.

If a SYSDEV-specific workflow conflicts with HSO/HACP Action, authorization, ledger or verification authority, HSO/HACP takes precedence for execution control. HSMART's canonical architecture/governance authority remains intact. The repository workpackage plans specify implementation ownership and acceptance criteria; they do not override these parent contracts.
