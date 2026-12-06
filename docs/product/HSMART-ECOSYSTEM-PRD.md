# HSMART–HSO Ecosystem PRD

**Product Requirements Document**  
**Document ID:** `HSMART-HSO-PRD-001`  
**Version:** `0.1.0-DRAFT`  
**Status:** `DRAFT — NOT APPROVED`  
**Prepared:** 7 December 2026 (WITA)  
**Scope:** HSMART, HSO, HSAR, HACP, UEDE, PRE/RPEDS and their governed capability/runtime ecosystem  
**Approval authority:** GOV-01  
**Proposed canonical repository path after approval:** `hsaidno-cpu/Hypersystem-Orchestrator/docs/product/HSMART-ECOSYSTEM-PRD.md`  
**Current approved-baseline status:** Not established by this document

> **Document-control notice.** This is a consolidated product-requirements draft. It records current evidence, accepted architectural direction, proposed product requirements, and unresolved decisions separately. It does not approve implementation, repository mutation, merge, deployment, credential provisioning, permission expansion, autonomy escalation, or any consequential operation. No requirement in this draft is considered approved merely because it appears here. GOV-01 approval must bind to the exact document version, digest, scope, and decision record.

---

## Executive Summary

The HSMART–HSO Ecosystem is intended to turn fragmented AI/software capabilities, specialist skills, plugins, agents, tools, data sources, and engineering assets into **governed, composable, verifiable product capabilities**.

The ecosystem must not optimize for the number of registered tools, agents, skills, repositories, or automations. It must optimize for the time and reliability with which a legitimate need is converted into a capability that is independently verified at its actual integration and execution boundary.

**North Star:** `Time to Verified Capability (TTV-C)` — elapsed time from an accepted, sufficiently scoped capability request to independent verification of the resulting capability at its declared target boundary.

The accepted target architecture direction is:

> **Distributed Intelligence. Federated Execution. Centralized Governance. Verifiable Evolution.**

Specialist runtimes may execute bounded work in separate environments. HSO/HACP remains the single master orchestration and governance plane. HSMART remains a distinct platform foundation and canonical source repository. HSAR owns structured component/capability anatomy and relationships. PRE/RPEDS owns roadmap lifecycle and milestone evaluation. Independent evaluators verify material outcomes. GOV-01 retains human approval authority for consequential operations and changes to governance or autonomy boundaries.

This PRD is a product-level contract. It defines **what outcomes and capabilities the ecosystem must deliver and why**. It does not replace system architecture specifications, repository governance, HSAR registries, HACP contracts, PRE roadmaps, engineering plans, or GitHub evidence.

### Current baseline at draft creation

- HSMART and HSO remain separate canonical repositories.
- The federated runtime architecture direction was accepted by the user on 6 December 2026; the associated technical contracts remain draft/not frozen, and that decision did not authorize implementation.
- The 6 December HACP audit classified overall status as partial, P0.1 acceptance blocked, HACP core not implemented, and not deployed.
- HACP P0.1 baseline acceptance remained blocked; P0.2 contract freeze, P0.3 durable Action Ledger, P0.4 central policy/approval, and P0.5 non-production vertical slice were recorded as not started.
- HSO has a restricted sandbox orchestration implementation with actual artifact creation, read-back verification, bounded recovery, and audit evidence. Universal plugin-skill invocation, generic MCP/HTTP dispatch, durable distributed state, and production operation are not thereby established.
- HSMART has an initial MVP decision artifact and substantial architecture/contract documentation. The evidence reviewed does not establish that the complete HSMART–HSO product baseline has been consolidated and formally approved.

The above is a dated evidence snapshot, not a live health check. Exact source revisions and statuses must be re-read before implementation or approval.

---

# 01. Product Identity

## 1.1 Product identity

**Product name:** HSMART–HSO Ecosystem  
**Canonical PRD name:** HSMART–HSO Ecosystem PRD  
**Document ID:** `HSMART-HSO-PRD-001`

**HSMART expansion:** Hypersystem Synchronization & Management Architecture for Revolutionary Technology.

The word *Revolutionary* is part of the established project name, not a verified product-performance claim. External claims of revolutionary capability must remain gated by demonstrated maturity, reliability, security, interoperability, and operational evidence.

## 1.2 Product category

A governed AI capability lifecycle and orchestration ecosystem. It combines platform foundations, capability discovery and registry, source and rights provenance, specialist routing, federated execution, independent verification, evidence management, lifecycle governance, and controlled evolution.

It is not merely:

- an AI-agent marketplace;
- a plugin directory or skills collection;
- a prompt library;
- a workflow automation tool;
- a single autonomous coding agent;
- a monolithic application or one-repository codebase.

## 1.3 Vision

Enable people and organizations to discover, understand, combine, build, operate, verify, and continuously improve AI/software capabilities across independently owned systems without losing provenance, control, security, or measurable accountability.

## 1.4 Mission

Reduce the time and risk required to transform a legitimate need into a reusable, independently verified capability by coordinating specialist intelligence, governed execution, explicit contracts, durable evidence, and human authority.

## 1.5 Positioning

For builders, operators, capability publishers, and ecosystem owners who need to use heterogeneous AI/software capabilities safely and effectively, HSMART–HSO provides a governed path from source discovery to verified capability. Unlike a static catalog or unconstrained autonomous agent, it distinguishes identity from readiness, planning from authorization, execution from verification, and declared capability from operational proof.

## 1.6 Product principles

1. **Capability over catalog size.** A registered identity is not an executable or verified capability.
2. **Evidence over assertion.** Documentation, status labels, model self-report, and successful mocks are not substitutes for evidence at the actual target boundary.
3. **One master control plane.** HACP evolves HSO's existing control-plane responsibilities; no competing master orchestrator or duplicate Action Ledger is permitted.
4. **Federated execution, centralized governance.** Compute can be distributed; authority, Action identity, policy semantics, canonical state, and closure remain singular.
5. **Explicit ownership.** Every material work package has one primary decision owner; supporting specialists must have distinct responsibilities.
6. **Fail closed.** Unknown identity, provenance, rights, permission, state, target, or evidence must not silently become eligible.
7. **Least privilege and bounded authority.** Agents and runtimes receive only scoped permissions for approved work.
8. **Independent verification.** The executor cannot be the sole authority for accepting its own material result.
9. **Reproducible evolution.** Every accepted change is tied to exact source revisions, scope, tests, evidence, and history.
10. **Zero Waste / value regeneration.** Findings or assets that cannot be used in their current form must be decomposed, value-mapped, converted/inverted, and recomposed where feasible. A state such as blocked, rejected, deferred, or deprecated does not by itself justify destroying recoverable value. This principle does not override security quarantine, legal restrictions, privacy obligations, or source-owner rights.
11. **No hidden maturity inflation.** `DOCUMENTED`, `REGISTERED`, `TESTED`, `VERIFIED`, `HOST_VERIFIED`, `OPERATIONAL`, and `PERFORMANCE_VALIDATED` are distinct states.
12. **Portable and replaceable execution.** Runtime engines and providers should be replaceable through versioned adapters, not become hidden policy authorities.

## 1.7 North Star definition

`TTV-C = t(independent verification accepted at declared target) - t(accepted intake)`.

The clock starts only when the intake has a stable identity, accountable owner, intended outcome, target boundary, constraints, and preliminary acceptance conditions. It stops only when independent verification confirms the declared capability at the target boundary and the evidence is recorded. A document-only result or mock-only invocation does not stop the clock for a runtime capability.

TTV-C must be segmented by work class: `REUSE`, `COMPOSE`, `INTEGRATE`, `EXTEND`, and `BUILD`. A single blended average would hide materially different work.

---

# 02. Problem & Opportunity

## 2.1 Core problem

AI/software capabilities are fragmented across repositories, plugin packages, skill definitions, agents, APIs, tools, data sources, and hosting environments. Finding a plausible component is easier than proving that it is authorized, compatible, callable, reliable, secure, and useful at the intended target.

The ecosystem therefore faces a gap between **knowledge accumulation** and **verified capability evolution**.

## 2.2 Problem statements

| ID | Problem | Consequence | Product response |
|---|---|---|---|
| PRB-01 | Capability identity and source provenance are fragmented or incomplete. | Duplicate, stale, unowned, or unlicensed components can enter plans. | Canonical identity, source pinning, provenance, rights, and lineage requirements. |
| PRB-02 | Catalog presence is easily mistaken for runtime availability. | Plans rely on tools or specialists that cannot actually be invoked. | Separate identity, eligibility, host activation, invocation, and operational proof states. |
| PRB-03 | Different systems use different lifecycle, status, and evidence semantics. | False completion, stale evidence, and contradictory reports. | Shared product-level lifecycle semantics and requirement/evidence traceability. |
| PRB-04 | Execution may be reported as success without target read-back or independent verification. | Incorrect or unsafe changes can be accepted. | Execution receipts, target-bound evidence, independent verification, and negative tests. |
| PRB-05 | Approval, policy, and execution authority can be duplicated across tools or agents. | Privilege escalation, replay, and unclear accountability. | One HSO/HACP master plane, scoped approvals, default-deny policy, and GOV-01 authority. |
| PRB-06 | Repository, data, and documentation changes can drift from their evidence and decisions. | Rework, unreproducible history, and invalid acceptance. | Exact revision binding, source manifests, evidence ledger, and reconciliation. |
| PRB-07 | Useful assets are discarded or duplicated when unsuitable in their current form. | Knowledge and engineering value are lost. | Decomposition, conversion/inversion, recomposition, and preserved lineage. |
| PRB-08 | Progress is measured by artifacts, counts, or task completion rather than validated outcomes. | More infrastructure can be built without improving user value. | TTV-C, outcome metrics, and evidence-based milestone acceptance. |

## 2.3 Opportunity

The ecosystem can create differentiated value by acting as the trust and capability-evolution layer across independently owned AI/software assets. Its value is not that it contains every tool. Its value is that it can determine which capability is suitable, under what authority, through which runtime, with what evidence, and with what measurable result.

## 2.4 Evidence versus assumptions

**Evidence-backed observations:** HSMART/HSO repositories and associated architecture, roadmap, registry, governance, and audit records exist; a restricted HSO sandbox orchestration path has been exercised; the 6 December federated architecture direction is accepted; HACP's durable core remains unimplemented according to the 6 December audit.

**Assumptions requiring discovery:** the initial primary audience is the ecosystem owner and internal engineering/operator users; third-party publishers and consumers may become important later; the willingness of external organizations to adopt the governance model, pricing, deployment model, and service-level commitments has not been validated in the evidence reviewed.

---

# 03. Users & Stakeholders

## 3.1 User groups

| User / actor | Primary job | Required product outcome | Validation status |
|---|---|---|---|
| Ecosystem owner / GOV-01 | Set direction and approve consequential scope, policy, and autonomy changes. | Exact-scope decision packages, trustworthy evidence, visible residual risk. | Authority is documented; broader user needs require discovery. |
| Product / program owner | Turn goals into ordered outcomes and measurable requirements. | Traceable PRD, backlog, roadmap, acceptance, and outcomes. | Role/person assignment and operating capacity need validation. |
| Platform engineer | Build and operate HSMART foundation services. | Stable interfaces, schemas, security controls, CI, deploy/rollback evidence. | Role model exists; staffing/runtime capacity not assumed. |
| Ecosystem operator | Discover and coordinate capabilities across HSO. | Eligibility, routing, plans, action state, monitoring, recovery, closure. | HSO architecture exists; universal operations not established. |
| Capability / plugin publisher | Register and maintain an independently owned capability. | Clear source, version, rights, package, contract, test, and release requirements. | Publisher model is a target; external publisher adoption not validated. |
| Capability consumer / application builder | Use a capability for a real workflow. | Discoverable, compatible, authorized, callable, supportable capability. | Personas and priority workflows require research. |
| Independent evaluator / security reviewer | Assess correctness, security, evidence quality, and acceptance. | Reproducible test target, counterevidence, clear independence, audit trail. | Evaluator role exists; reviewer runtime capacity is not assumed active. |
| Specialist runtime / agent | Execute bounded work under a scoped contract. | Explicit inputs, outputs, permissions, runtime identity, stop rules, and receipts. | System actor, not a human persona; individual runtime readiness varies. |
| Data / knowledge steward | Maintain corpus, source identity, lineage, and controlled synchronization. | Reproducible ingestion, provenance, conflict handling, and read-back. | Stewardship ownership and operating workflow require ratification. |

## 3.2 Authority model

- **GOV-01:** sole human approval authority for consequential governance decisions and changes to autonomy boundaries in the current internal model.
- **HSMART:** owns its own repository, platform source, and platform release lifecycle.
- **HSO/HACP:** owns ecosystem orchestration, capability eligibility, routing, policy enforcement, canonical operational Action state, and closure semantics.
- **HSAR:** owns structured component/capability anatomy, relationships, provenance, and lineage records; it does not execute work.
- **PRE/RPEDS:** owns roadmap lifecycle, milestone evaluation, adaptation, and closure; it is not the operational Action Ledger.
- **Specialist owners:** retain domain decisions within declared responsibility boundaries.
- **Independent Evaluator:** supplies independent assessment; it does not approve its own implementation or change its own evidence.

## 3.3 Unresolved stakeholder decisions

Named human Product Owner, Platform Owner, Security Owner, Operations Owner, external publisher/consumer representative, and formal reviewer assignments must not be fabricated. Their appointments, responsibilities, and effective dates remain subject to the relevant governance records.

---

# 04. Product Strategy

## 4.1 Value proposition

Convert scattered AI/software assets into trusted, reusable, governed capabilities while preserving independent ownership and enabling measurable evolution.

## 4.2 Strategic outcomes

| Outcome ID | Desired outcome | Observable proof |
|---|---|---|
| OUT-01 | A user can move from a legitimate need to a well-scoped capability request. | Intake record with outcome, scope, target, owner, constraints, and acceptance conditions. |
| OUT-02 | The ecosystem can identify the correct source and ownership of each candidate capability. | Immutable source pin, version, digest, rights/permission state, owner, and lineage. |
| OUT-03 | Candidate capabilities can be evaluated and selected rationally. | Evaluation dossier, assumptions, dependencies, compatibility, risks, and decision rationale. |
| OUT-04 | Work is routed to the right primary owner and bounded specialists. | Validated plan/DAG, ownership and handoff contracts. |
| OUT-05 | Authorized work can execute in a suitable isolated runtime. | Named runtime, adapter, scoped grant, execution receipt, and target read-back. |
| OUT-06 | Results can be independently verified and accepted. | Independent verification result, negative tests, evidence digest, and acceptance record. |
| OUT-07 | Capability health and lifecycle remain current. | Reconciliation, freshness, drift detection, and lifecycle state with history. |
| OUT-08 | Useful value is preserved and recomposed as the ecosystem evolves. | Reuse/extension/conversion record and preserved source lineage. |
| OUT-09 | Ecosystem decisions are measurable and auditable. | TTV-C, guardrail metrics, evidence completeness, decision history, and residual risk. |

## 4.3 Decision pipeline

Product requirements must support the following capability-evolution path:

`DISCOVER → RECONCILE → DECOMPOSE → EVALUATE → DECIDE → INTEGRATE → VERIFY → OPERATE → LEARN / RECOMPOSE`.

The decision set for a candidate capability is `REUSE`, `COMPOSE`, `INTEGRATE`, `EXTEND`, or `BUILD`. The selected path must be justified by evidence, cost/effort, risk, compatibility, and expected outcome. The ecosystem should prefer reuse or composition when suitable, but must not force reuse where it compromises correctness or safety.

## 4.4 Strategic alignment

- **HSMART:** platform foundation and platform-level contracts.
- **HSO:** ecosystem coordination, orchestration, routing, and capability governance.
- **HSAR:** anatomy, identity relationships, and source/evidence lineage.
- **HACP:** single master orchestration and governance plane within HSO.
- **UEDE:** cross-system development coordination and verified capability evolution, subject to reconciliation with the HACP single-master rule; UEDE must not become a second master.
- **PRE/RPEDS:** roadmap stage and milestone authority.
- **EFR:** evidence artifact, digest, provenance, and attestation coordination.
- **CVR:** value regeneration through decomposition, value mapping, conversion/inversion, recomposition, and validation; not an alternate control plane.
- **SOM:** specialist/runtime candidate recommendation; recommendation alone never authorizes dispatch.

---

# 05. Product Scope

## 5.1 In scope

1. Ecosystem identity, component ownership, and repository boundaries.
2. Capability, plugin, skill, agent, runtime, adapter, and specialist identity distinctions.
3. Source discovery, reconciliation, immutable source pins, content digests, and provenance.
4. Rights, license, permission, dependency, and distribution eligibility records.
5. Capability decomposition, analysis, evaluation, compatibility checks, and evidence classification.
6. Capability decisions: reuse, compose, integrate, extend, or build.
7. Specialist routing, plan compilation, dependency graphs, and handoff contracts.
8. One HSO/HACP control plane for policy, approval, Action lifecycle, dispatch coordination, reconciliation, and closure.
9. Federated specialist runtime integration through named, replaceable adapters.
10. Execution receipts, target read-back, independent verification, evidence storage, and audit.
11. Durable state, idempotency, leases/fencing, retries, recovery, and compensation where justified.
12. Governed data/corpus ingestion, knowledge synchronization, and lineage.
13. Mission Control / observability as an operational read model and human control interface.
14. PRE/RPEDS roadmap and milestone alignment without creating duplicate Action authority.
15. Capability health, quality, performance validation, lifecycle, and value regeneration.

## 5.2 Out of scope for this PRD baseline

- Treating every registered plugin, skill, or agent as active or executable.
- Unrestricted autonomous merge, deployment, credential provisioning, permission changes, production mutations, or self-expansion of authority.
- A second master orchestrator, duplicate Action Ledger, or competing lifecycle authority.
- A forced HSMART/HSO monorepo migration.
- Replacing GitHub as code/revision/CI source of truth or replacing PRE as roadmap authority.
- Replacing specialist domain truth owners or granting HSO authority over their domain decisions.
- Assuming Notion is the canonical operational Action Ledger.
- Committing to a specific commercial model, external SLA, global multi-tenant service, or public marketplace before discovery and approval.
- Hard-coding Kestra, Temporal, or another workflow engine as a policy/approval authority before comparative evaluation and a bounded proof of concept.

## 5.3 System boundaries and canonical ownership

| System | Owns | Must not become |
|---|---|---|
| HSMART | Platform architecture, platform source, foundational platform contracts, platform data/services as implemented. | HSO capability catalog owner or an assumed live execution service before evidence. |
| HSO | Ecosystem identity, capability coordination, routing, eligibility, shared contracts, orchestration and ecosystem governance. | A duplicate of every specialist or an unbounded autonomous agent. |
| HACP | The single HSO master plane for policy, approval, Action state, planning, dispatch coordination, verification orchestration, audit and recovery. | A second master above HSO or a separate competing authority. |
| HSAR | Component/capability anatomy, relationships, source provenance, dependencies, and lifecycle/evidence references. | Execution engine or duplicate code repository. |
| UEDE | Cross-system development coordination and product-to-capability evolution functions. | A second master control plane or alternate Action Ledger. |
| PRE/RPEDS | Roadmap, stage lifecycle, milestone evaluation, adaptation, and closure. | Operational Action state store. |
| EFR | Evidence packaging, digest, provenance and attestation coordination. | An independent certification authority without qualified verification. |
| CVR | Value-preserving decomposition, conversion/inversion, recomposition, and validation. | Permission bypass, quarantine bypass, or governance authority. |
| GitHub | Source code, branches, commits, PRs, CI results, and engineering release records. | Product policy or human approval authority. |
| Notion | Human-readable project knowledge, decisions, roadmaps, documentation, and navigation. | Code source of truth or canonical operational Action Ledger. |

---

# 06. Functional Requirements

## 6.1 Requirement conventions

Each requirement has a stable ID. IDs must not be reused. A change to meaning requires versioned change history and traceability. Priority definitions:

- **P0:** mandatory for a safe first end-to-end verified capability slice.
- **P1:** necessary for a usable, repeatable, multi-capability ecosystem.
- **P2:** advanced evolution, optimization, analytics, or productization.

Requirement status in this draft is `PROPOSED` unless explicitly identified as existing evidence. Existing evidence never means the complete requirement is already met.

## 6.2 Core functional requirements

| ID | Priority | Requirement | Acceptance intent | Primary owner |
|---|---|---|---|---|
| REQ-ECO-001 | P0 | The system shall create a stable intake record for every material product/capability request, including requester, objective, intended outcome, scope, target, constraints, risk class, owner, and stop conditions. | Intake is complete enough to plan; missing critical fields fail closed or remain explicitly unresolved. | HSO/HACP |
| REQ-ECO-002 | P0 | The system shall resolve every candidate component to a canonical identity, source owner, repository/source URI, immutable revision, version, and content digest where applicable. | Source and identity can be independently read back; ambiguous identity is not eligible. | HSO + HSAR |
| REQ-ECO-003 | P0 | The system shall record source rights, license, permission, redistribution constraints, dependencies, and eligibility state separately from technical compatibility. | Unresolved rights or permission blocks prohibited use/distribution; no inferred grant. | HSO |
| REQ-ECO-004 | P0 | The system shall distinguish capability, specialist, plugin, skill, agent, runtime, adapter, host, and orchestrator as separate entities with explicit relationships. | Registry records do not conflate identity, package, runtime, and owner. | HSAR |
| REQ-ECO-005 | P0 | The system shall assign each work package exactly one primary decision owner and declare all supporting specialists with distinct responsibilities. | Plans reject missing, conflicting, or duplicate primary ownership. | HSO/HACP |
| REQ-ECO-006 | P0 | The system shall evaluate candidate capabilities for evidence, health, ownership, dependencies, security, rights, compatibility, host support, runtime availability, and expected value before recommending adoption. | Eligibility decision lists every failed, unknown, or satisfied condition. | HSO + specialist evaluators |
| REQ-ECO-007 | P0 | The system shall support explicit capability disposition decisions: `REUSE`, `COMPOSE`, `INTEGRATE`, `EXTEND`, and `BUILD`, each with rationale and evidence. | Decision is reproducible and mapped to a requirement and owner. | Product owner + HSO |
| REQ-ECO-008 | P0 | The system shall compile accepted work into a dependency-validated plan with package IDs, owner, inputs, outputs, preconditions, dependencies, target, permissions, time/cost constraints where known, and acceptance tests. | Invalid DAGs, cycles, missing owners, and unresolved prerequisites are blocked. | HSO/HACP |
| REQ-ECO-009 | P0 | The system shall apply a default-deny policy decision before any side-effecting dispatch. | Unauthorized, unknown, stale, or over-scoped actions cannot execute. | HACP |
| REQ-ECO-010 | P0 | Consequential actions shall require an exact-scope GOV-01 approval bound to Action ID, target, operation, base and exact head SHA where relevant, scope digest, evidence/CI state, expiry, and replay-resistant nonce. | Any material change to scope, target, head, evidence, or expiry invalidates the approval. | HACP + GOV-01 |
| REQ-ECO-011 | P0 | The system shall maintain one canonical Action identity and lifecycle across intake, plan, dispatch, execution, recovery, verification, and closure. | No duplicate master ledger or ambiguous Action authority. | HACP |
| REQ-ECO-012 | P0 | Every execution shall use a named runtime/adapter with declared identity, version, trust boundary, environment, permissions, input/output contract, and health/readiness evidence. | Unknown runtime, implicit host, or undeclared adapter cannot be treated as eligible. | HSO/HACP + runtime owner |
| REQ-ECO-013 | P0 | Every execution shall produce a machine-readable receipt containing Action/work-package IDs, exact target, runtime and adapter identity, source revisions, start/end state, inputs/outputs digests, exit/result state, retry/recovery details, and evidence references. | Receipt is schema-validated and bound to the actual execution. | HACP + runtime owner |
| REQ-ECO-014 | P0 | Material results shall be independently verified through target read-back and declared acceptance tests. | Executor self-report alone cannot set a capability to verified. | Independent Evaluator |
| REQ-ECO-015 | P0 | The system shall preserve append-only event history and evidence references for material state changes, approvals, execution, verification, recovery, and closure. | Events are ordered, attributable, integrity-checked, and retrievable. | HACP + EFR |
| REQ-ECO-016 | P0 | The system shall support idempotency, bounded retries, lease/fencing semantics, cancellation, and explicit recovery/compensation rules for supported operations. | Duplicate delivery cannot silently duplicate side effects; uncertain outcomes require reconciliation, not blind replay. | HACP |
| REQ-ECO-017 | P1 | The system shall detect stale or drifted source, contract, approval, CI, capability, and evidence records and invalidate affected readiness states. | Stale evidence cannot be used to approve a changed target without revalidation. | HSO/HACP + HSAR |
| REQ-ECO-018 | P1 | The system shall support capability lifecycle transitions from discovery through analysis, implementation, testing, verification, host verification, operation, performance validation, and retirement/deprecation with history. | Every transition has preconditions, evidence, owner, and timestamp. | HSAR + HSO |
| REQ-ECO-019 | P1 | The system shall maintain an Evidence-Bound Capability Graph connecting requirements, capabilities, sources, dependencies, owners, hosts, Actions, tests, receipts, verifications, and outcomes. | Every operational capability can be traversed back to its originating requirement and evidence. | HSAR + EFR |
| REQ-ECO-020 | P1 | The system shall support controlled discovery and ingestion of external knowledge/capability sources while preserving original identity, source license, retrieval time, revision, transformation history, and rights status. | Ingestion does not imply adoption, execution, or redistribution rights. | HSAR + HSO |
| REQ-ECO-021 | P1 | The system shall provide controlled cross-repository and cross-platform synchronization with desired/observed state, explicit authority, conflict rules, idempotency, and read-back. | Sync is auditable; disabled or failed writes are visible and never reported as success. | HSO/HACP |
| REQ-ECO-022 | P1 | The system shall provide Mission Control views for requirements, capability readiness, Actions, approvals, risks, blockers, evidence freshness, runtime health, costs, and roadmap gates. | UI is a read model/control interface; decisions still pass through HACP policy and authority. | HSO |
| REQ-ECO-023 | P1 | The system shall support PRE/RPEDS roadmap integration without duplicating the operational Action lifecycle or changing stage state without authorized evidence. | A roadmap milestone can reference Actions and evidence but cannot forge their state. | PRE + HSO |
| REQ-ECO-024 | P1 | The system shall record capability reuse, recomposition, extension, and value-regeneration lineage. | Reused or transformed assets retain identity/provenance and are not silently discarded. | HSAR + CVR |
| REQ-ECO-025 | P1 | The system shall support runtime/provider replacement through explicit adapter contracts and compatibility tests. | Engine replacement does not transfer policy, identity, Action, approval, or verification authority to the engine. | HSO/HACP |
| REQ-ECO-026 | P1 | The system shall expose specialist/runtime recommendation separately from authorization and dispatch. | A recommendation (including SOM output) cannot trigger execution by itself. | HSO/HACP |
| REQ-ECO-027 | P2 | The system should support portfolio-level capability health, cost/performance comparisons, reuse opportunities, and outcome analytics. | Comparisons disclose measurement basis, sample size, uncertainty, and version. | Product analytics |
| REQ-ECO-028 | P2 | The system should support controlled productization/distribution workflows for eligible capabilities and publishers. | Publication is gated by source rights, package, security, support, version, and release criteria. | HSO + publisher |

## 6.3 9E evaluation requirement

The ecosystem's evaluation framework shall support the canonical 9E method as a structured evaluation contract. The exact 9E dimension definitions, scoring scales, evidence rules, and acceptance thresholds must be attached as a versioned contract before automated enforcement. Until then, 9E is an intended evaluation method, not a claim of complete automated implementation.

At minimum, each evaluation must preserve: dimension identity, question/rubric, evidence, counterevidence, finding, confidence, assumptions, limitations, score (if justified), recommendation, evaluator, and version.

## 6.4 Current implementation evidence boundary

| Area | Evidence available in reviewed records | Product requirement still open |
|---|---|---|
| HSMART MVP | Initial MVP boundary and deterministic text-transformer vertical slice are documented. | Confirm scope remains aligned to the ecosystem product; prove complete end-to-end behavior and formal acceptance. |
| HSO orchestration | Restricted sandbox workflow has real dispatch, artifact read-back, bounded retry/recovery, and CI evidence. | Generic specialist/plugin invocation, named-host adapters, durable multi-worker state, and production controls. |
| HSAR | Registry and component records exist. | Complete source coverage, current source pins, evidence-bound graph, live runtime validation. |
| HACP | Detailed architecture and governance baseline exists; PR #70 is draft/unmerged in the audit snapshot. | Contract freeze, durable Action Ledger, central policy/approval, durable workflow adapter, end-to-end vertical slice. |
| UEDE | Federated architecture and coordination design exist. | Reconcile role as cross-system development capability under the single HACP master-plane rule; prove implementation. |
| PRE | R0–R9 lifecycle and roadmap records exist. | Ensure milestones are bound to exact evidence and never double as Action state. |

---

# 07. Non-functional Requirements

Numeric service levels are intentionally not invented. The system must first capture a representative workload baseline, define threat/risk classes, and obtain approval for measurable targets. The requirements below are testable qualitatively now; numeric thresholds remain `TBD` unless a signed source already defines them.

| ID | Priority | Requirement | Verification |
|---|---|---|---|
| NFR-SEC-001 | P0 | Default-deny authorization; least privilege; explicit actor, runtime, target, operation, and environment scopes. | Positive/negative authorization tests; unauthorized action demonstrably blocked. |
| NFR-SEC-002 | P0 | Secrets and signing keys must not be exposed in source, logs, receipts, or UI; support rotation and revocation. | Secret scanning, redaction tests, rotation/revocation exercise. |
| NFR-SEC-003 | P0 | Runtime isolation and egress controls must match workload risk and trust boundary. | Isolation, egress, and escape-resistance tests appropriate to the runtime. |
| NFR-SEC-004 | P0 | Approval tokens/records must be target- and scope-bound, time-limited, and replay-resistant. | Scope mutation, expiry, nonce replay, stale SHA, and changed CI negative tests. |
| NFR-INT-001 | P0 | Every material state and evidence object must have stable IDs and deterministic serialization/digests where needed. | Schema, canonicalization, digest, and read-back tests. |
| NFR-INT-002 | P0 | Duplicate event delivery and worker retries must be safe for supported operations. | Repeated message, timeout-after-side-effect, and retry tests. |
| NFR-REL-001 | P0 | Unknown or inconsistent state must stop progression rather than be promoted to success. | Fault injection and fail-closed state-transition tests. |
| NFR-REL-002 | P1 | Supported workflows must expose recovery, cancellation, timeout, compensation, and human escalation semantics. | Failure-mode tests and recovery drills. |
| NFR-REL-003 | P1 | Backup, restore, and recovery objectives must be defined from actual workload and risk. | Restore drill, integrity check, and approved RPO/RTO targets. |
| NFR-AUD-001 | P0 | Material actions and decisions must be attributable and auditable; evidence must be integrity-protected. | Audit-chain/signature validation and event completeness tests. |
| NFR-AUD-002 | P1 | Evidence retention, deletion, and legal hold rules must be explicit and comply with source/rights/privacy obligations. | Retention-policy review and lifecycle tests. |
| NFR-OBS-001 | P1 | Expose health, queue, workflow, failure, latency, cost, freshness, and verification metrics with source/time basis. | Telemetry completeness and dashboard/source read-back. |
| NFR-PERF-001 | P1 | Latency, throughput, concurrency, and resource targets must be derived from representative workload tests, not arbitrary assumptions. | Repeatable load tests and signed target baseline. |
| NFR-SCALE-001 | P2 | The ecosystem should scale capability and worker count without creating additional policy or Action authorities. | Multi-worker and horizontal-scaling tests preserving one ledger and policy semantics. |
| NFR-PORT-001 | P1 | Workflow engines, worker runtimes, and hosting providers should be replaceable through versioned adapters. | Adapter conformance suite and engine replacement proof of concept. |
| NFR-USE-001 | P1 | Users must be able to distinguish proposed, eligible, authorized, executing, verified, operational, blocked, stale, and unknown states. | Usability review and state-label comprehension test. |
| NFR-MAINT-001 | P1 | Contracts, migrations, schemas, and capability manifests must be versioned and backward-compatibility behavior documented. | Compatibility suite, migration/reversal tests, and schema governance. |
| NFR-PRIV-001 | P0 | Personal, confidential, and source-restricted data must be classified, access-controlled, minimized, and excluded from unauthorized training/distribution. | Data-flow review, access tests, and retention/deletion tests. |

---

# 08. User Journeys

## 8.1 Journey A — Need to verified capability

1. A user submits a capability request with an intended outcome and target.
2. HSO/HACP normalizes the request, assigns an Action ID, records scope, owner, constraints, risk, and stop conditions.
3. Source/knowledge reconciliation identifies existing assets, their owners, revisions, rights, dependencies, and confidence.
4. HSAR records component identities and relationships; the candidate is classified as discovered, analyzed, or unknown without inflating maturity.
5. Specialist evaluation assesses fitness, health, compatibility, risks, and value; the decision is `REUSE`, `COMPOSE`, `INTEGRATE`, `EXTEND`, or `BUILD`.
6. HSO selects one primary owner, adds only necessary supporting specialists, and compiles a dependency-valid plan.
7. HACP evaluates policy and requests exact-scope GOV-01 approval where required.
8. An approved plan is dispatched to a named, isolated runtime through a declared adapter.
9. The runtime emits a receipt tied to the real target and exact source revisions.
10. An independent verifier reads back the target and runs acceptance/negative tests.
11. HACP records the result, EFR references the evidence, HSAR updates the capability graph, and PRE receives milestone evidence where applicable.
12. The user receives the outcome, verification status, limitations, cost/time evidence, and next safe action.

## 8.2 Journey B — Add a specialist runtime

1. A capability gap is documented with evidence; a new runtime is not created merely because it is fashionable.
2. The runtime proposal states owner, purpose, supported capabilities, trust boundary, data access, permissions, host, dependencies, cost, failure modes, and alternatives.
3. HSO checks whether an existing runtime/adapter can satisfy the need.
4. If a new runtime remains justified, versioned contracts and conformance tests are proposed.
5. Security and independent evaluation review the runtime boundary.
6. GOV-01 approval is obtained for any consequential authority, infrastructure, credential, or autonomy change.
7. A sandbox proof establishes actual execution, target read-back, audit, recovery, and isolation.
8. Only then can a runtime/capability move to the corresponding verified state.

## 8.3 Journey C — Source or contract changes after approval

1. A source commit, artifact digest, contract, scope, permission, CI state, or target changes.
2. HSO detects that existing evidence/approval no longer matches the new state.
3. The affected eligibility and approval records become stale or require revalidation.
4. The plan cannot reuse stale approval as if it were still valid.
5. New review, tests, and approval are obtained within the changed exact scope.

## 8.4 Journey D — Failure and recovery

1. Runtime failure, timeout, partial effect, or uncertain result is recorded.
2. HACP determines whether the action is safe to retry, requires reconciliation, can be compensated, or must stop for human review.
3. Idempotency keys, leases/fencing, retry limits, and target read-back prevent duplicate side effects.
4. Recovery produces a separate receipt and preserves the original failure history.
5. Independent verification confirms the final state before closure.

## 8.5 Journey E — Value regeneration

1. An asset, skill, dataset, workflow, or capability is found unsuitable in its current form.
2. The system records why, preserves source identity and restrictions, and decomposes the asset into components/value claims.
3. Recoverable positive value is mapped; negative findings are converted into safeguards, tests, design constraints, or alternative uses where appropriate.
4. Components are recomposed or integrated into a suitable new form.
5. The new result is tested and independently verified, with complete lineage to the source and transformation history.

---

# 09. System & Integration Requirements

## 9.1 Logical integration model

The integration topology must preserve the following boundaries:

- **HSMART platform boundary:** platform-specific identity, access, data, API/gateway, audit, runtime, and foundational services as separately implemented and accepted.
- **HSO/HACP master boundary:** request intake, capability eligibility, route arbitration, planning, policy, approval, Action identity/state, dispatch coordination, verification orchestration, recovery, and closure.
- **HSAR knowledge boundary:** component/capability identity, anatomy, dependencies, relationships, source provenance, and evidence lineage.
- **Federated runtime boundary:** isolated execution environment with named adapter, versioned contract, scoped permission, runtime identity, receipt, and health/readiness evidence.
- **PRE/RPEDS boundary:** roadmap stages, milestones, gates, adaptation, and closure.
- **EFR boundary:** evidence artifact indexing, digest/provenance, and attestation coordination.
- **Mission Control boundary:** human-facing read model and command interface; all state-changing commands must pass through HSO/HACP policy.

## 9.2 Integration requirements

| ID | Requirement | Current status / constraint |
|---|---|---|
| INT-001 | HSMART and HSO shall remain separate canonical repositories with explicit, versioned interfaces. | Existing architecture direction. |
| INT-002 | Cross-system reads/writes shall declare source authority, scope, identity, and reconciliation rule. | Partially documented; each adapter requires acceptance. |
| INT-003 | Capability invocation shall use named host/runtime adapters with authentication, scoped authorization, egress policy, timeout, receipt, and verification. | Universal plugin/MCP invocation not established. |
| INT-004 | All material execution requests shall use a common Action/Plan/Receipt/State/Approval/PolicyDecision contract family. | HACP contract freeze not complete. |
| INT-005 | Runtime engines shall remain replaceable and shall not own policy, identity, approval, Action state, or final verification. | Accepted architecture direction; technical contracts remain draft. |
| INT-006 | The target durable Action Ledger shall have one canonical owner and support transactional event handling, idempotency, leases/fencing, and auditable state transitions. | HSO-owned PostgreSQL 16 is proposed; authority ratification and physical target selection/provisioning remain open in the 6 Dec audit. |
| INT-007 | Notion shall serve as project knowledge/decision/roadmap documentation; GitHub shall serve as engineering source/commit/CI evidence. | Existing documented boundary. |
| INT-008 | Supabase or other data services may support auxiliary application/read-model functions only within an approved data-authority design. | Data-authority cutover proposal remains pending ratification in the HACP audit. |
| INT-009 | PRE state changes shall be evidence-bound and remain owned by PRE/RPEDS. | PRE operating contracts and roadmap records exist; live automation/acceptance must be verified. |
| INT-010 | A workflow engine (e.g. Kestra or Temporal) shall be selected only after comparative evaluation and a bounded PoC. | No engine selection is treated as final by this PRD. |
| INT-011 | All external connectors shall declare provider identity, permission scope, authentication, rate limits, failure semantics, data class, and audit behavior. | Connector coverage and live operation are partial. |
| INT-012 | Contracts shall support version negotiation, compatibility testing, and explicit deprecation. | Product requirement; implementation coverage varies. |

## 9.3 Canonical data ownership (proposed)

| Data domain | Proposed authority | Non-authority / projection |
|---|---|---|
| HSMART platform source and release | HSMART GitHub repository | HSO/Notion projections |
| HSO ecosystem source, catalog, contracts, orchestration | HSO GitHub repository | HSMART/Notion projections |
| Component/capability anatomy and lineage | HSAR registry under its accepted source model | Notion views and Mission Control read models |
| Roadmap stage/milestone | PRE/RPEDS canonical roadmap source | HSO Action status and dashboard projections |
| Operational Action and execution state | HSO/HACP-owned durable ledger after approved cutover | Kestra/Temporal execution metadata, Notion history, dashboard projections |
| Approval and governance decision | GOV-01 decision record in the authorized governance register | Agent/evaluator recommendation or UI status |
| Code/CI evidence | GitHub commits, PRs, workflows, artifacts | Notion index and Mission Control display |
| Evidence artifacts | EFR/evidence store as formally selected | External service execution logs alone |

The HSO PostgreSQL 16 Action Ledger is a proposed target in the 6 December HACP audit, not a provisioned or ratified operational fact. The physical provider, region, endpoint, retention, backup, and access model require explicit decision and evidence.

---

# 10. Governance & Autonomy

## 10.1 Governance invariants

1. GOV-01 is the sole human approval authority in the current internal model for consequential operations and governance/autonomy-boundary changes.
2. No agent, runtime, evaluator, workflow engine, plugin, UI, or connector may grant itself authority.
3. No second master orchestrator, Action Ledger, or lifecycle authority may be introduced.
4. A recommendation is not authorization; a plan is not approval; dispatch is not verification; completion is not acceptance.
5. Consequential approval must bind to the exact scope and evidence state.
6. A stale SHA, changed scope, changed target, changed CI result, expired approval, or replayed nonce invalidates the approval.
7. Merge, deployment, production mutation, credential provisioning, branch protection/ruleset changes, permission expansion, and autonomy escalation require the relevant explicit authority and approved packet.
8. Security quarantine, source-owner restrictions, legal restrictions, and privacy controls cannot be bypassed by value-regeneration or reuse workflows.

## 10.2 Approval contract (product-level requirement)

An approval request must include at least:

- stable Action ID and approval ID;
- requesting principal and accountable owner;
- target repository/system/environment and exact operation;
- base SHA and exact proposed head SHA where source changes apply;
- canonical scope digest and enumerated permitted effects;
- risk classification and relevant policy decision;
- exact CI/test/security evidence references and digests;
- expiry, nonce, and replay-protection reference;
- rollback/recovery plan and residual risk;
- explicit approval outcome and decision record.

Approval must not be inferred from a general conversation, previous approval, broad project authorization, successful CI, or an AI reviewer output.

## 10.3 Autonomy maturity

The ecosystem uses explicit autonomy/maturity gates. HSMART's G1–G5 proof discipline and HACP's P0/P1 implementation gates are related but not interchangeable.

| Gate family | Meaning | Product-level rule |
|---|---|---|
| HSMART G1–G5 | Governed foundation; live ecosystem connectivity; real specialist invocation; closed-loop autonomous engineering; reliability and security. | Each gate requires its own declared acceptance criteria and evidence; no marketing or readiness claim before proof. |
| HACP P0.1–P0.5 | Exact baseline reconciliation; contract freeze; durable Action Ledger; policy/GOV-01 approval; non-production vertical slice. | HACP P0 gates remain sequential; downstream work cannot be assumed passed by architectural documentation. |
| PRE R0–R9 | Intake through closure and learning. | PRE remains roadmap lifecycle authority; stage advancement requires evidence and its own acceptance decision. |

## 10.4 Current governance status

As of the HACP audit dated 6 December 2026: overall HACP disposition was partial; P0.1 acceptance blocked; P0.2–P0.5 not started; core HACP not implemented and not deployed. The federated runtime direction was accepted by the user on 6 December, while technical contracts remained draft/not frozen and implementation was not authorized by that decision.

---

# 11. Capability Requirements

## 11.1 Entity distinctions

The registry and product interfaces must treat the following as distinct entities:

- **Source:** repository, package registry, API, dataset, or other origin of an asset.
- **Component:** a software or knowledge element with an owner and defined boundary.
- **Capability:** a versioned function with inputs, outputs, preconditions, permissions, risks, and failure semantics.
- **Specialist:** the accountable domain owner or role responsible for a decision/work package.
- **Plugin/skill/agent:** packaging or interaction forms that may expose one or more capabilities.
- **Runtime:** the environment in which a capability executes.
- **Adapter:** the controlled interface between the runtime and a host/tool/target.
- **Host:** the platform that provides invocation and execution context.
- **Orchestrator:** the authority-coordinated planner/dispatcher for a defined scope; HACP is the single ecosystem master plane.

A plugin name or skill file is not proof of an installable package, host indexing, callability, runtime readiness, or operational capability.

## 11.2 Minimum capability record

Every capability considered for adoption or execution must have:

1. Stable capability ID and canonical name.
2. Source owner, source URI, repository/package identity, exact revision, and content digest.
3. Version and compatibility contract.
4. Purpose, domain, primary owner, and responsibility boundary.
5. Inputs, outputs, schemas, preconditions, postconditions, and failure semantics.
6. Dependencies and dependency constraints.
7. Rights/license/redistribution and data-access constraints.
8. Permission scopes, risk class, and trust boundary.
9. Tests, negative tests, known limitations, counterevidence, and evaluation version.
10. Host/runtime/adapter identity and observed readiness where applicable.
11. Execution receipts and independent verification evidence where applicable.
12. Lifecycle state, freshness, history, and linked requirements.

## 11.3 Capability state model

Lifecycle status and evidence strength must be represented separately. Suggested lifecycle sequence:

`DISCOVERED → ANALYZED → IMPLEMENTED → TESTED → VERIFIED → HOST_VERIFIED → OPERATIONAL → PERFORMANCE_VALIDATED`.

Additional states such as `BLOCKED`, `REJECTED`, `STALE`, `DEPRECATED`, `QUARANTINED`, and `REVOKED` describe constraints or disposition and must preserve history and recoverable value where lawful and safe.

Evidence maturity should distinguish at minimum:

- `CLAIMED` — stated but not yet supported by accepted evidence;
- `EVIDENCE_VERIFIED` — evidence has been independently checked against a declared requirement/target;
- `PERFORMANCE_VALIDATED` — performance and outcome have been measured against an approved workload/baseline.

A capability may be `IMPLEMENTED` while not `VERIFIED`; it may be `VERIFIED` in a sandbox while not `HOST_VERIFIED` for another host; it may be host-verified while not yet operationally supported. No automatic promotion is allowed.

## 11.4 Capability acceptance rule

A capability is eligible for a production or consequential workflow only when the applicable evidence exists for its exact version, source revision, host/runtime, permissions, target, and operating environment. Missing fields must be represented as `UNKNOWN`/`NOT_PROVIDED`, not inferred.

---

# 12. Data & Knowledge Requirements

## 12.1 Core data entities

The ecosystem must support canonical records for:

- Product requirement and acceptance criterion;
- user need / workflow / outcome;
- system, component, capability, specialist, plugin, skill, agent, runtime, adapter, host;
- source repository, package, version, revision, license, rights, owner;
- dependency, compatibility, integration edge, contract version;
- evaluation, finding, assumption, counterevidence, risk;
- Action, work package, plan, policy decision, approval, execution receipt, event;
- test, verification, evidence artifact, attestation, digest;
- roadmap item, milestone, stage, change, decision, incident, recovery;
- capability health, performance, cost, and outcome measurement;
- value-regeneration transformation and lineage.

## 12.2 Provenance and lineage

Every ingested or transformed artifact must preserve source identity, retrieval/creation time, exact source revision where available, original content digest, transformation method/version, rights status, responsible actor, destination artifact identity, and evidence linking source to derived result.

A derived asset must never overwrite or silently replace the original source record. Recomposition creates a new version/entity with links to all relevant inputs and transformations.

## 12.3 Data quality and status rules

- Unknown is a valid explicit value; it is not an error to hide.
- `DOCUMENTED` is not `VERIFIED`.
- `CI PASS` applies only to the exact tested revision and workflow context.
- A successful mock/schema test is not evidence of actual host invocation.
- A tool catalog count is not a capability-readiness metric.
- A sync request is not a successful sync; read-back is required.
- A Notion status projection must not upgrade or replace canonical evidence from GitHub/HACP/PRE.
- Conflicting sources must be recorded and reconciled; last-edited time alone does not resolve authority.

## 12.4 Corpus and knowledge operations

Ingestion must be idempotent, incremental, source-aware, rights-aware, and reversible where practical. It must support content hashing, duplicate detection, semantic overlap analysis, dependency reconstruction, data classification, access restriction, source freshness, and explicit quarantine.

No source adapter or corpus ingestion pipeline may be layered over a database/migration lineage whose history cannot be reproduced. Existing source and migration lineage must be reconciled before dependent ingestion is accepted.

## 12.5 Retention, access, and privacy

Retention and deletion rules must respect source licenses, contracts, applicable law, privacy, data minimization, and operational audit needs. Access to sensitive or restricted material must be role- and purpose-bound. The product must keep provenance even when the underlying content cannot lawfully be stored or redistributed; in those cases, metadata and permitted evidence references should be retained within authorized limits.

---

# 13. Acceptance Criteria

## 13.1 Product-level acceptance criteria

The ecosystem cannot be declared product-accepted merely because its documentation, repositories, CI workflows, dashboards, or component counts exist. The following are mandatory acceptance conditions for a first end-to-end verified capability slice.

| AC ID | Acceptance condition | Required evidence |
|---|---|---|
| AC-001 | One real user need is captured as an approved, traceable request with measurable outcome and target. | Intake record, owner, scope, baseline, and acceptance contract. |
| AC-002 | The selected capability has canonical identity, exact source revision/digest, owner, rights state, dependencies, and compatibility evidence. | Source manifest, registry read-back, rights/eligibility record. |
| AC-003 | Evaluation and reuse/compose/integrate/extend/build decision are reproducible. | Evaluation dossier, alternatives, rationale, assumptions, counterevidence. |
| AC-004 | A valid plan has one primary owner per work package and explicit dependencies/handoffs. | Validated plan/DAG and routing receipt. |
| AC-005 | Policy blocks unauthorized work and any required approval is exact-scope, current, and replay-resistant. | Positive/negative policy tests, approval packet, nonce/expiry/scope validation. |
| AC-006 | A named runtime/adapter executes the capability against the actual declared target. | Runtime identity, permission evidence, execution receipt, target reference. |
| AC-007 | The target is read back and independently verified against acceptance criteria, including negative tests. | Independent verifier output, target digest, test reports, counterevidence. |
| AC-008 | Failure and retry/recovery behavior are bounded, auditable, and safe under duplicate/uncertain delivery. | Fault-injection tests, idempotency and recovery receipts, final read-back. |
| AC-009 | All material state transitions, approvals, code/source versions, and evidence can be traced end-to-end. | Event chain/ledger, source-to-artifact manifest, requirement traceability report. |
| AC-010 | Mission Control or equivalent reporting distinguishes proposal, authorization, execution, verification, and operational status correctly. | Dashboard read-back versus canonical sources; negative status-inflation tests. |
| AC-011 | Capability value and lineage are preserved when assets are transformed, recomposed, or reused. | CVR transformation record, parent/child lineage, rights and security checks. |
| AC-012 | The result improves a declared user outcome and TTV-C/guardrail measurements can be calculated. | Before/after baseline, measurement method, sample/workload context, outcome review. |

## 13.2 Negative acceptance tests

At minimum, tests must prove that the product:

- blocks execution when source identity or rights are unresolved;
- blocks a route when no accountable primary owner exists;
- blocks dispatch when runtime/host/adapter is not qualified;
- rejects approvals with changed scope, target, SHA, CI state, expiry, or replayed nonce;
- refuses to promote execution success to verified without independent target read-back;
- refuses to treat mocks, documentation, or catalog status as operational evidence;
- refuses blind replay after an uncertain side effect;
- invalidates stale evidence following source or contract drift;
- prevents specialist runtimes from authorizing their own work or changing central policy;
- preserves original sources and lineage through transformation;
- blocks prohibited distribution/ingestion despite technical compatibility;
- reports disabled or failed synchronization as not completed.

## 13.3 Acceptance authority

Technical tests supply evidence. Independent evaluation supplies an assessment. PRE owns roadmap milestone evaluation. GOV-01 records the human approval where required. None of these functions can be substituted by a status label, a self-review, or the builder's own declaration.

---

# 14. Success Metrics

## 14.1 North Star and supporting metrics

Targets are `TBD` until workload baselines, instrumentation, and measurement definitions are approved. The product must not invent SLOs or percentages to make a dashboard look complete.

| Metric ID | Metric | Definition / calculation | Guardrail |
|---|---|---|---|
| KPI-001 | Time to Verified Capability (TTV-C) | Median and P90 elapsed time from accepted intake to independent verification at declared target. Segment by REUSE/COMPOSE/INTEGRATE/EXTEND/BUILD. | Exclude or separately report incomplete, blocked, or incomparable cases; never stop clock at documentation-only completion. |
| KPI-002 | First-pass verification rate | Capabilities accepted by independent verification on first eligible verification attempt / total eligible verification attempts. | Segment by risk, capability type, and target host. |
| KPI-003 | Evidence completeness | Required evidence fields present and validated / required evidence fields for the relevant lifecycle state. | Missing or unknown evidence must not be silently imputed. |
| KPI-004 | False-readiness rate | Capabilities declared ready that fail a subsequent required host/runtime/operational check / capabilities declared ready and checked. | Any false-ready event requires root-cause and state correction. |
| KPI-005 | Source/provenance coverage | Eligible capabilities with exact source identity, revision, digest, owner, and rights state / eligible capabilities. | Rights and ownership are mandatory, not optional completeness bonuses. |
| KPI-006 | Actual invocation success | Successful, independently read-back-verified invocations / eligible invocation attempts. | Mock-only and dry-run results reported separately. |
| KPI-007 | Approval integrity | Consequential actions with valid exact-scope approval and successful enforcement / consequential actions requiring approval. | Target is complete enforcement; exceptions are incidents, not normal variance. |
| KPI-008 | Recovery integrity | Recoverable failures resolved without duplicate/unauthorized side effect / recoverable failure cases. | Report uncertain outcomes and compensation separately. |
| KPI-009 | Reuse and composition yield | Verified capabilities delivered through reuse/compose/integrate/extend / all verified capabilities. | Do not optimize reuse at the expense of fitness, rights, or safety. |
| KPI-010 | Cost per verified capability | Direct execution, evaluation, infrastructure, and human review cost / independently verified capability. | Report cost allocation and scope; do not hide human review cost. |
| KPI-011 | Requirement traceability | Approved requirements linked to implementation, tests, evidence, and owner / approved requirements in scope. | Coverage alone does not prove correctness. |
| KPI-012 | Capability freshness | Eligible capability records within their approved freshness window / eligible capability records. | Freshness window must be defined by risk and change rate. |

## 14.2 SLO and target-setting policy

1. Capture current workload and failure distribution.
2. Segment by capability class, risk, host/runtime, and environment.
3. Establish baseline with sufficient sample size and confidence disclosure.
4. Propose targets and guardrails based on user impact and operational feasibility.
5. Obtain approval from the accountable owner and GOV-01 where the target changes governance or release policy.
6. Version the measurement definition; historical data must remain interpretable after changes.

---

# 15. Product Roadmap

## 15.1 PRD production sequence

| Stage | Goal | Exit condition | Current draft disposition |
|---|---|---|---|
| PRD-0 — Source Reconciliation | Inventory authoritative documents, commits, contracts, decisions, rights, and evidence. | Source register, freshness, exact revisions, conflict/unknown log. | Partial; based on reviewed source records, not an exhaustive forensic scan. |
| PRD-1 — Product Discovery & Requirements Extraction | Reconstruct users, problems, workflows, outcomes, and constraints. | Evidence-backed discovery; assumptions and unknowns explicitly owned. | Draft; needs formal validation. |
| PRD-2 — Requirement Normalization | Normalize FR/NFR, priorities, acceptance, metrics, and traceability. | No unresolved duplicate/conflicting normative requirements; decisions recorded. | Draft; requirements proposed here. |
| PRD-3 — Independent Evaluation | Assess completeness, consistency, feasibility, security, and testability. | Independent review report and resolved/captured findings. | Not performed for this version. |
| PRD-4 — GOV-01 Review & Approval | Freeze exact PRD revision and scope. | Exact version/digest, decision ID, approver, effective date, residual risk. | Not approved. |
| PRD-5 — Controlled Implementation Alignment | Map accepted requirements to existing systems, PRE roadmap, work packages, code, and tests. | No duplicate roadmap/control authority; approved traceability matrix and bounded packages. | Not authorized by this PRD draft. |

## 15.2 Technical roadmap alignment

The roadmap below records current HACP sequencing from the 6 December audit. It is not a new independent roadmap and does not supersede PRE/RPEDS.

| Stage | Product outcome | Entry/exit principle | Observed status in 6 Dec audit |
|---|---|---|---|
| F0 — Foundation Closure | Reconcile baseline, sources, contracts, authority, and evidence. | No higher-level build on unreproducible or unresolved foundations. | Foundation closure still has blockers in related records. |
| P0.1 — Baseline & Compatibility Reconciliation | Exact source refs, CP-01–CP-09 mapping, PR dependencies, ownership/data authority, and Mission Control state reconciled. | Acceptance requires exact-head, source, and authority reconciliation. | Technical baseline captured; acceptance blocked. |
| P0.2 — Contract Freeze | Freeze Action, Plan, ExecutionReceipt, State, Approval, and PolicyDecision contracts, version rules, transitions, and negative tests. | No durable core implementation before accepted contract baseline. | Not started. |
| P0.3 — Durable Action Ledger | HSO-owned durable state with transactional inbox/outbox, idempotency, leases/fencing, migrations, and audit. | Physical database target and data authority must be approved and provisioned. | Not started. |
| P0.4 — Policy & GOV-01 Approval | Central policy and exact-scope approval, expiry, nonce/replay protection, and risk classes. | Approval semantics must be frozen and enforced. | Not started. |
| P0.5 — Non-production Vertical Slice | HSO API → durable workflow adapter → isolated worker → receipt → independent verification → durable read-back. | Actual end-to-end target execution and read-back; no mock substitution. | Not started. |
| P1 — Persistent HACP Core | Operate durable state, event flow, idempotency, routing, approval, recovery, and verification. | Depends on accepted P0 exit. | Not authorized by this PRD. |
| P2+ — Federated Host/Runtime Expansion | Add qualified specialist runtimes and named adapters. | Each runtime requires distinct need, ownership, contract, trust boundary, and acceptance. | Future; no blanket activation. |
| Productization | Eligible distribution, publisher/consumer workflows, operational support, and outcome analytics. | Depends on rights, support, security, release, and operational evidence. | Future. |

## 15.3 Release strategy

Release by evidence-backed capability slices, not by broad promises or component counts. Every release must identify included requirements, exact code revisions, migration/rollback plan, compatible source/runtime versions, residual risks, verification results, and accountable acceptance.

---

# 16. Risk & Assumption Register

## 16.1 Risks

| Risk ID | Risk | Impact | Mitigation / evidence needed | Current status |
|---|---|---|---|---|
| RSK-001 | Product requirements remain distributed across architecture, roadmap, registry, and governance documents. | Conflicting scope and duplicated work. | Approve this single PRD; retain source documents as domain-specific authorities. | Open; this draft is first consolidation. |
| RSK-002 | User personas and priority workflows are not fully validated. | Product can optimize for internal architecture rather than real user outcomes. | Conduct structured discovery and baseline workflow observation. | Open. |
| RSK-003 | PRD could be mistaken for implementation authorization. | Unauthorized changes or autonomy escalation. | Explicit status, approval packet, and bounded GOV-01 decision. | Controlled by this document's notice; ongoing. |
| RSK-004 | HACP P0 acceptance and core implementation remain incomplete. | Product cannot yet guarantee durable governed execution. | Close P0 gates sequentially with exact-head evidence. | Open; 6 Dec audit says P0.1 blocked and P0.2–P0.5 not started. |
| RSK-005 | HSO capability inventory may be mistaken for callable/operational inventory. | Failed routing and false readiness. | Require host/runtime evidence and separate state dimensions. | Open; universal invocation not established. |
| RSK-006 | Source/rights provenance coverage is incomplete or stale. | Legal, security, and reproducibility exposure. | Reconcile source manifests and rights before eligibility. | Open; source reconciliation remains partial in reviewed audits. |
| RSK-007 | Duplicate authority across HACP, UEDE, PRE, HSAR, or Mission Control. | Conflicting state and approval decisions. | Enforce one master plane and domain ownership boundaries. | Architecture direction accepted; contracts require reconciliation. |
| RSK-008 | Data authority/physical PostgreSQL 16 target unresolved. | No durable canonical Action state. | Ratify data-authority design, choose provider, provision and test restore. | Open in 6 Dec audit. |
| RSK-009 | Workflow engine selected without representative comparative evidence. | Lock-in, operational gaps, or unnecessary complexity. | Run bounded Kestra/Temporal or other candidate PoC against PRD requirements. | Open. |
| RSK-010 | Numeric performance/SLO targets invented before workload baseline. | Misleading readiness and cost decisions. | Measure first; approve target-setting method. | Avoided in this draft; baseline open. |
| RSK-011 | Builder or runtime self-verifies material results. | Undetected defects and biased acceptance. | Independent evaluator and target read-back. | Control required. |
| RSK-012 | Security quarantine or legal restrictions conflict with value regeneration. | Unsafe reuse or unauthorized processing. | Treat security/legal controls as hard boundaries; preserve metadata where content use is prohibited. | Control required. |
| RSK-013 | Requirements and evidence drift after source changes. | Stale approvals and invalid tests. | Exact SHA/digest binding, freshness checks, invalidation, revalidation. | Control required. |
| RSK-014 | Cross-system synchronization reports success without actual write/read-back. | False project status and data divergence. | Idempotent sync with canonical authority, receipts, and read-back. | Open in reviewed records. |

## 16.2 Assumptions requiring validation

- Initial product usage is primarily internal and owner-led; external publishers/consumers are later product segments.
- The target delivery model should remain provider-neutral and support hosted or distributed execution where allowed.
- Human approval is required for consequential changes, while bounded low-risk work may be automated after an explicitly approved policy and maturity gate.
- A first verified vertical slice can be selected that demonstrates the whole lifecycle without requiring every future runtime or plugin.
- Existing documents and assets contain reusable value and should be reconciled rather than discarded.

These are assumptions, not verified market or operational facts.

## 16.3 Open decisions

| Decision ID | Decision required | Proposed owner | Blocking impact |
|---|---|---|---|
| DEC-001 | Confirm formal Product Owner and accountable product stakeholder roles. | GOV-01 | Product discovery, priority, and acceptance ownership. |
| DEC-002 | Approve target user segments and first three priority workflows. | Product Owner / GOV-01 | Scope and measurement baseline. |
| DEC-003 | Ratify the cross-system data authority and physical PostgreSQL 16 target. | GOV-01 + HSO | HACP durable ledger. |
| DEC-004 | Select workflow engine after comparative PoC. | HSO architecture owner + GOV-01 as required | P0.5 implementation. |
| DEC-005 | Freeze canonical Action/Plan/Receipt/State/Approval/PolicyDecision contracts. | HSO/HACP + independent evaluator | P0.2 and downstream implementation. |
| DEC-006 | Reconcile UEDE's exact responsibility under the single HACP master-plane rule. | HSMART/HSO owners + GOV-01 | Avoid duplicate control authority. |
| DEC-007 | Ratify numeric SLO, TTV-C baselines, and operational cost targets. | Product/Operations owner + GOV-01 | Performance and release acceptance. |
| DEC-008 | Select the first complete ecosystem vertical slice. | Product Owner + HSO + HSMART | P0.5 acceptance. |
| DEC-009 | Confirm canonical approved PRD storage location and synchronization policy. | GOV-01 | Normative document control. |

---

# 17. Traceability Matrix

## 17.1 Requirement-to-system mapping

| Requirement group | HSMART | HSO/HACP | HSAR | PRE/RPEDS | EFR/CVR | Evidence / acceptance |
|---|---|---|---|---|---|---|
| Intake, scope, Action, policy, approval | Platform identity/access support where implemented | Primary owner | Link identities/evidence | Roadmap reference only | Evidence references | Intake, approval, Action state, negative policy tests |
| Source identity, rights, provenance | Platform source contracts as relevant | Ecosystem source/catalog coordination | Primary anatomy/lineage owner | Source references | Provenance/attestation | Exact source revision, digest, owner, rights, lineage |
| Capability evaluation and disposition | Consumer contracts | Primary coordinator and route arbiter | Capability/component relationships | Milestone/decision reference | Findings and transformations | Evaluation dossier, 9E record, decision rationale |
| Plan, dispatch, runtime, recovery | Foundation interfaces as relevant | HACP primary authority | Capability/runtime links | Roadmap tracking only | Execution evidence | Plan DAG, adapter tests, receipt, recovery receipt |
| Independent verification | Platform tests where target is HSMART | Orchestrates but cannot self-accept | Evidence graph references | Acceptance/milestone record | Evidence packaging | Independent target read-back and negative tests |
| Data/corpus/knowledge | Platform data contracts | Sync/orchestration owner | Canonical source/lineage records | Roadmap evidence | Digest/transform lineage | Reproducible ingestion and sync read-back |
| Outcome and product metrics | Platform telemetry as applicable | Ecosystem-level measurement | Capability version/owner joins | Outcome evaluation | Evidence references | TTV-C and guardrail calculation with baseline |

## 17.2 Initial requirement traceability register

| Requirement IDs | Product capability | Candidate implementation artifacts | Verification evidence required | Baseline state |
|---|---|---|---|---|
| REQ-ECO-001–008 | Governed intake, source reconciliation, capability evaluation, routing, and planning | HSO CP-01–CP-05; catalog/source registries; HSAR; UEDE integration contracts | Intake fixture, identity/provenance tests, rights eligibility tests, valid/invalid DAG tests | Existing partial documents and registries; end-to-end status not established. |
| REQ-ECO-009–011 | Policy, approval, and canonical Action state | HACP policy/approval/state modules; Action/PolicyDecision contracts; HSO ledger | Default-deny tests, exact-scope approval, replay/expiry tests, ledger read-back | HACP P0.2–P0.4 not started in 6 Dec audit. |
| REQ-ECO-012–014 | Federated runtime execution and independent verification | Runtime manifest, HSO adapters, worker contracts, execution receipts, verifier | Actual named-host invocation, receipt validation, target read-back, independent acceptance | Restricted sandbox path exists; universal plugin/MCP invocation not established. |
| REQ-ECO-015–016 | Audit, idempotency, leases, and recovery | HSO runtime audit; HACP ledger/inbox/outbox; recovery contracts | Duplicate/uncertain delivery, recovery, audit integrity, restore drills | Sandbox evidence exists; durable distributed HACP core not implemented. |
| REQ-ECO-017–021 | Drift, lifecycle, EBCG, ingestion, and sync | HSAR lifecycle/registry, source adapters, HSO reconciliation and sync | Stale-state invalidation, idempotent ingestion, rights tests, sync read-back | Partial; source and synchronization reconciliation remains open. |
| REQ-ECO-022–028 | Mission Control, PRE, value regeneration, adapter replacement, analytics, distribution | Mission Control, PRE/RPEDS, CVR, adapter conformance, release registry | Read-model correctness, milestone proof, lineage, engine replacement, release gates | Mission Control UI and roadmap structures exist; several operational links not verified. |
| NFR-SEC-001–004 | Security and approval integrity | HSMART policy foundations; HACP policy/approval; runtime isolation | Negative auth, secret handling, isolation, approval replay tests | Partial controls; central HACP approval service not implemented. |
| NFR-INT-001–002 / NFR-AUD-001 | Deterministic contracts and auditability | HSO schemas, HACP contracts, EFR | Canonicalization/digest, idempotency, audit-chain/signature validation | Schema and sandbox evidence exist; complete durable contract set not frozen. |
| NFR-REL-001–003 / NFR-OBS-001 | Fail-closed operation, recovery, telemetry | HACP state/recovery, Mission Control, runtime monitors | Fault injection, recovery/restore drill, telemetry tests | Partial sandbox evidence; operational SLOs not set. |
| NFR-PERF-001 / NFR-SCALE-001 / NFR-PORT-001 | Performance, scale, portability | Runtime adapters, workflow engine adapter, deployment/IaC | Representative load, multi-worker, engine/provider replacement PoC | Targets and engine decision remain open. |

## 17.3 Traceability rule

A requirement is not complete merely because a file, issue, PR, test, dashboard, registry entry, or architecture diagram references it. A requirement may be marked `VERIFIED` only when:

1. its owner and acceptance condition are explicit;
2. implementation is tied to an exact source revision;
3. tests exercise the exact revision and relevant target boundary;
4. evidence is retrievable, integrity-checked, and provenance-bound;
5. independent evaluation has addressed counterevidence and limitations;
6. the authorized acceptance decision is recorded;
7. residual risks and operating constraints remain visible.

---

# Appendix A — Source & Evidence Register

This register records sources inspected while preparing version `0.1.0-DRAFT`. It is not a complete forensic inventory of every document in HSMART, HSO, HSAR, HACP, or UEDE. Last-edited time is not treated as proof of authority; the source-specific authority and exact revision remain controlling.

| Ref | Source | Date / revision observed | What it supports | Limitation |
|---|---|---|---|---|
| SRC-001 | [HSMART Project Headquarters](https://app.notion.com/p/41f99868397f81819211f2254fffcb4d) | Latest fetched project snapshot includes 25 Nov 2026 updates. | HSMART governance, PR/CI snapshots, KM gates, repository boundaries. | Historical snapshots are retained; not every status is current as of this PRD date. |
| SRC-002 | [HSMART MVP Decision Record](https://github.com/hsaidno-cpu/HSMART/blob/main/docs/foundation/MVP-DECISION-RECORD.md) | Referenced from HSMART task records; exact current main content was not independently read back in this preparation. | Initial deterministic MVP boundary, demo text-transformer, non-goals, acceptance-test concept. | Formal approval and latest exact content must be rechecked. |
| SRC-003 | [HSMART Master Architecture Specification](https://github.com/hsaidno-cpu/HSMART/blob/main/docs/architecture/HSMART-MASTER-ARCHITECTURE-SPECIFICATION.md) | Referenced in HSMART terminology record. | HSMART platform architecture and data/system boundary. | Exact current main SHA/content requires re-read before implementation. |
| SRC-004 | [HSMART Progressive Completion Control](https://app.notion.com/p/42099868397f8100adc1f016d0994669) | 25 Nov 2026 fetched snapshot. | KM 0/KM 1 gate logic and blocking of KM 2 until PC-007 acceptance. | Historical snapshot; later exact-state refresh required. |
| SRC-005 | [HSMART KM 0–KM 1 Closeout](https://app.notion.com/p/42099868397f81668bdd-e4e0be5b61ec) | 22–25 Nov 2026 records. | MVP, Charter, role, risk, stack, CI and approval boundaries. | Contains historical updates and changing task states; read latest block before use. |
| SRC-006 | [HSO Responsibility Matrix](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/bab0665e817487f68274cb6dc93b15be6bef9440/architecture/RESPONSIBILITY-MATRIX.md) | HSO main snapshot `bab0665e817487f68274cb6dc93b15be6bef9440`; file blob SHA `06bb052aee4e4725be0a16bc8c8eb55e1f52bf01`. | HSO system boundary, routing, and separation from PRD authoring, PRE, evaluator, and engineering owners. | Exact source revision must be re-read before change work. |
| SRC-007 | [HSO Super-Orchestrator Control Plane](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/bab0665e817487f68274cb6dc93b15be6bef9440/architecture/SUPER-ORCHESTRATOR-CONTROL-PLANE.md) | HSO main snapshot `bab0665e817487f68274cb6dc93b15be6bef9440`; file blob SHA `9e40e13e88d228d242ec05b6968b6b761fd1e3c7`. | HSO as single ecosystem control plane; restricted sandbox runtime evidence and non-operational boundaries. | Contains dated checkpoint content; newer HACP audit governs current HACP status. |
| SRC-008 | [HSO HACP Architecture & Governance Baseline v1.1](https://app.notion.com/p/42899868397f812580e7d87379760dc0) | Fetched 6 Dec 2026. | HACP topology, six-plane target, subsystem responsibilities, PG16 proposed Action Ledger, approval and execution architecture. | Architecture-only/proposed; no HACP core deployment claimed. |
| SRC-009 | [HACP Progress & Evidence Audit — 6 Dec 2026](https://app.notion.com/p/42e99868397f81fe9727e53bcbdbd1cb) | Audit dated 6 Dec 2026; HSO main inspected at `bab0665e817487f68274cb6dc93b15be6bef9440`; HSMART main inspected at `26bf979401499b503fc33f1dbe3247f495ad5659`. | Current HACP P0 disposition, source baselines, implementation gaps, database/provider status, and open PR #70. | Snapshot is dated; re-read main heads and PRs before any implementation. |
| SRC-010 | [Federated Autonomous Runtime Architecture decision record](https://app.notion.com/p/42e99868397f81da9355f4833cab4419) | 6 Dec 2026; blueprint SHA-256 `34c31033cc62057277128842f99683ad65d653bb7da8b34c891cc45789a70da7`. | Accepted architecture direction: federated specialist runtimes, one HACP master plane, one human authority, one lifecycle, independent verification. | Direction accepted; blueprint contracts draft/not frozen; implementation not authorized by the decision. Blueprint file was not attached to the Notion page in the fetched record. |
| SRC-011 | [HSO Ecosystem Architecture & Governance v1.3](https://app.notion.com/p/42099868397f814385deff19668c2ba7) | Fetched 6 Dec 2026. | HSO's current documented architecture and restricted runtime pilot history. | Page retains historical checkpoints; HACP audit dated 6 Dec is used for latest HACP disposition. |
| SRC-012 | [PRE operating contract — R0 to R9](https://app.notion.com/p/42299868397f81c4bbb7e989c993cb2e) | Fetched record dated 24 Nov 2026. | PRE lifecycle ownership and distinction from operational Action state. | Operational automation and current roadmap state require fresh verification. |
| SRC-013 | [HSAR Component Registry — Requirements & Product Engineering](https://app.notion.com/p/42899868397f818c8176f0c5f5cd85bf) | Fetched 30 Nov 2026; component `HSAR-COMP-64`, version `0.1.0`. | PRD/user-journey/FR/NFR/acceptance-matrix specialist exists as a packaged skill. | Host indexing/callability and runtime invocation were `NOT_VERIFIED`/`NOT_RUN`. |
| SRC-014 | [HSO Master Roadmap & Milestones](https://app.notion.com/p/42299868397f81d09bc2ff5885fd6471) | Fetched database on 7 Dec 2026. | HSO roadmap structure and milestone/evidence tracking. | Specific rows must be queried before mapping requirements to delivery work. |
| SRC-015 | [HSMART–HSO Architectural Decision Registry](https://app.notion.com/p/42299868397f81e8abc5c9366dfa5377) | Fetched database on 7 Dec 2026. | Cross-system ADR authority and decision status model. | Individual decisions must be fetched and reconciled before implementation. |

### Source freshness and conflict rules

- HSMART main SHA in the 6 December HACP audit is `26bf979401499b503fc33f1dbe3247f495ad5659` (inspected 25 Nov 2026). This PRD does not assert that it remains the latest main commit on 7 Dec.
- HSO main SHA in the 6 December HACP audit is `bab0665e817487f68274cb6dc93b15be6bef9440` (inspected 2 Dec 2026). This PRD does not assert that it remains the latest main commit on 7 Dec.
- The HACP architecture page contains older branch/base observations in its historical record. The 6 December HACP progress audit is used for the dated P0 status snapshot; exact live GitHub read-back is still required before change work.
- Repository main, branch, PR head, and CI result are separate evidence objects. CI passes from an older head must not be transferred to a rebased or changed head.
- An accepted architecture direction is not equivalent to a frozen technical contract, accepted product requirement, implementation authorization, or deployment approval.

---

# Appendix B — Glossary

| Term | Meaning in this PRD |
|---|---|
| Action | Canonical governed unit of work in HSO/HACP with identity, state, policy, execution, evidence, and closure. |
| Capability | Versioned function with declared inputs, outputs, dependencies, permissions, and failure semantics. |
| EBCG | Evidence-Bound Capability Graph linking capability identity and relationships to sources, requirements, Actions, tests, receipts, and outcomes. |
| EFR | Evidence Factory/Registry functions for evidence packaging, digest, provenance, and attestation coordination. |
| HACP | HSO Autonomous Control Plane / Hyperloop Autopilot; the single HSO master orchestration and governance plane. |
| HSAR | HSO System Anatomy & Architecture Registry. |
| HSMART | Hypersystem Synchronization & Management Architecture for Revolutionary Technology. |
| HSO | Hypersystem Orchestrator. |
| PRE/RPEDS | Progressive Roadmap Evaluator / related roadmap lifecycle authority. |
| TTV-C | Time to Verified Capability. |
| UEDE | Universal Ecosystem Development Engine; cross-system development coordination, not a second master control plane. |
| CVR | Continuous Value Regeneration through decomposition, value mapping, conversion/inversion, recomposition, and validation. |
| Verified | A state supported by evidence checked against explicit acceptance conditions at the declared target boundary. |

---

# Appendix C — Change Control & Approval Record

| Field | Value |
|---|---|
| Document ID | `HSMART-HSO-PRD-001` |
| Version | `0.1.0-DRAFT` |
| Status | `DRAFT — NOT APPROVED` |
| Change summary | Initial cross-ecosystem product requirements consolidation. |
| Prepared date | 7 December 2026 (WITA) |
| Prepared by | Drafted for GOV-01 review; no formal Product Owner appointment inferred. |
| Independent evaluator | Not assigned / not performed for this version. |
| GOV-01 decision ID | `PENDING` |
| Approved version / digest | `PENDING` |
| Effective date | `PENDING` |
| Implementation authorization | `NOT GRANTED BY THIS DOCUMENT` |

## Required approval packet

Before this PRD becomes the normative product baseline, prepare:

1. Exact document path, version, byte count, and SHA-256 digest.
2. Source reconciliation manifest with exact current repository SHAs and source freshness.
3. Independent product/requirements/security/architecture evaluation and findings.
4. Resolution or explicit acceptance of every P0 open decision and critical assumption.
5. Confirmed Product Owner and accountable stakeholder appointments, where required.
6. GOV-01 exact-scope decision binding the approved version/digest and the scope of adoption.
7. A separate controlled implementation-alignment package; PRD approval alone must not authorize code changes, merge, deployment, or autonomy escalation.

---

**End of document — HSMART-HSO-PRD-001 v0.1.0-DRAFT**