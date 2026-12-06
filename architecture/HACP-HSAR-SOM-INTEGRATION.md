# HACP ↔ HSAR-SOM Integration Contract

**Contract ID:** HSO-HSAR-SOM-001  
**Version:** 0.1.0  
**Status:** PROPOSED / P0.1 INTERFACE RECONCILIATION  
**Consumer:** HSO/HACP Route Arbiter and Plan Compiler  
**Provider:** HSAR Situational Orchestration Mesh (HSAR-SOM)  
**Human approval authority:** GOV-01

## 1. Purpose and placement

HSAR-SOM is an adaptive planning and leadership resolver inside HSAR. HACP consumes its signed decision receipt as a routing proposal. It does not add another orchestrator, lifecycle, Action ledger, policy decision point or approval authority.

The interface is intentionally one-way in authority: HSO gives SOM a digest-bound task and capability context; SOM returns a recommendation; HSO independently validates the receipt and decides whether to accept the recommendation into an HSO Plan.

The normative machine-readable envelope is [hso-hsar-som-integration.schema.json](../contracts/hso-hsar-som-integration.schema.json). The nested decision receipt is governed by the existing [HSAR-SOM contract](../contracts/hsar-som.schema.json), specifically the `decision_receipt` definition. This contract does not replace or fork that existing schema.

## 2. Request binding

Before calling the resolver, HSO supplies a bounded request containing:

- HSO Action identity, task ID/revision and canonical task digest.
- Exact scope digest, context revision, graph revision and capability-graph digest.
- Required capabilities, risk level and current G0–G5 gate.
- HSO governance-policy reference.
- Source/evidence snapshots or immutable references sufficient to reproduce the resolver context.

The task, graph, scope and capability evidence must describe the same planning snapshot. If any digest, revision or relevant source freshness changes, the proposal is stale and must be recomputed. SOM must not silently enlarge scope or infer capabilities not present in the supplied evidence.

## 3. Decision receipt and HSO validation

SOM returns the existing versioned decision receipt. HSO verifies, independently:

1. The receipt schema and canonical digest.
2. The resolver signature against the configured SOM decision-signing trust key.
3. Audit-anchor presence, digest linkage and integrity.
4. Exact task ID/revision/digest, scope digest and context revision binding.
5. Exact graph revision/digest and capability-assurance digest binding.
6. Evidence references, signatures, key roles, expiry, source binding and freshness.
7. Leadership eligibility against task risk and the required assurance level.
8. Policy compatibility with A0–A3 action class, S0–S5 authority, target/environment and G0–G5 maturity gate.

Claimed-only capabilities are visible for diagnosis but cannot establish eligible leadership or verified coverage. High- and critical-risk work requires performance-validated capability evidence. SOM's `READY` status is a planning result, not a permission or execution result.

A failed, stale, unsigned, incomplete, out-of-scope or policy-incompatible receipt is rejected or blocked. HSO does not patch the receipt to make it eligible.

## 4. Authority boundary

| Concern | Sole authority | SOM boundary |
|---|---|---|
| Ecosystem Action identity and lifecycle state | HSO/HACP | Read task context; cannot create, mutate or close an Action |
| Policy decision and action eligibility | HSO/HACP | May return capability/coverage evidence; cannot allow, deny or rewrite policy |
| Final accepted route and Plan/DAG | HSO/HACP | Proposes one leader and bounded specialists; HSO accepts or rejects |
| Human approval | GOV-01 | Cannot approve, infer approval or convert leader selection into consent |
| Execution dispatch and worker permissions | HSO/HACP | Cannot invoke a specialist, issue a credential or dispatch a worker |
| Independent verification and VERIFIED/CLOSED | HSO CP-07 / HACP | Cannot self-certify execution, acceptance or closure |

Required receipt invariants remain: `execution_authorization=NOT_GRANTED`, `approval_state=UNCHANGED`, and `permission_state=UNCHANGED`. SOM must not modify Action state, issue approval, change permission, dispatch execution, declare VERIFIED or modify policy.

## 5. Planning output

Only after independent validation may HSO consume the proposed leader, collaborators, capability coverage, missing capabilities and explanation. HSO then:

- Re-runs route arbitration and policy checks against its authoritative registries.
- Chooses exactly one primary owner for each work package.
- Adds supporting specialists only for distinct required outputs or controls.
- Compiles the accepted route into the canonical HSO Plan/DAG.
- Records the SOM decision ID, receipt digest, validation result and source references as evidence on the HSO audit chain.

A SOM recommendation that cannot produce one eligible leader becomes a blocker or a request for human re-scope; it never triggers a speculative fallback specialist.

## 6. Failure, freshness and recovery

Reject or pause when the graph or task digest changes, an evidence record expires, a signature/audit anchor fails, the assurance threshold is not met, a specialist becomes unavailable, or the policy/gate changed after the decision. A replacement leader requires a new SOM decision and a new HSO route validation.

The eventual HACP checkpoint binds the accepted Plan digest, Action ID, current state version and evidence watermark. Resumption must revalidate the route and policy against that checkpoint. The SOM receipt cannot resume an execution or replay a non-idempotent action by itself.

## 7. Acceptance levels

| Level | Evidence | Meaning |
|---|---|---|
| Contract specified | Schema and ownership rules are versioned | Architecture only |
| Contract tested | Positive and negative fixtures prove binding and fail-closed behavior | Interface behavior in tests; no live invocation |
| Host invocation verified | Named host, exact versions and a real invocation receipt are independently read back | Host-level capability evidence |
| Operational leadership accepted | Current signed source/performance evidence, calibrated representative benchmarks, live transfer and recovery acceptance, and explicit GOV-01 adoption disposition | Eligible only within the accepted task/risk/gate scope |

**Current state:** contract proposed; PR #78 source merge accepted by GitHub, but operational leadership acceptance is NOT_ACCEPTED. Signed-evidence collection was SKIPPED in the inspected workflow, and live HSO host invocation remains NOT_RUN. The interface does not confer execution or approval authority.

## 8. P0 boundary

This P0.1 interface reconciliation does not freeze the HACP Action, Plan, ExecutionReceipt, State, Approval or PolicyDecision contracts. Those are P0.2 deliverables. It does not authorize runtime invocation, production credentials, deployment, branch protection changes, merge or autonomy escalation.
