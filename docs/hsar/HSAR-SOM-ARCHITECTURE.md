# HSAR Situational Orchestration Mesh (HSAR-SOM)

**Contract:** 1.0.0-draft  
**Status:** Additive architecture proposal. Existing HSAR v0.3.0 remains authoritative until GOV-01 accepts this proposal and a governed adoption change is approved.

## 1. Architectural intent

HSAR-SOM changes orchestration from a fixed hierarchy into a context-aware capability network. It does not flatten or replace component anatomy. It adds a separate graph for capabilities, collaboration relationships and task-scoped role assignments.

The graph answers four questions without conflating them:

1. Structure: what is a component made of? Use existing composition and dependency relationships.
2. Expertise: what can each component demonstrably do? Use capability profiles with provenance and evidence.
3. Collaboration: which components overlap, complement, validate or depend on each other?
4. Leadership: who should coordinate this task and phase, given priority, risk, evidence and availability?

A superhead title is not a permanent leadership privilege. A plugin, skill or subskill can lead when its demonstrated capability fit is strongest.

## 2. Architectural principles

1. No Permanent Orchestration Supremacy.
2. Situational Leadership.
3. Collaborative Authority.
4. Overlap Means Collaboration.
5. Dynamic Role Assignment.
6. Adaptive Leadership Transfer.
7. Capability-Based Participation.
8. Multi-Agent Synergy.
9. Traceable Collaboration.
10. Governance Integrity.

An overlap is not a conflict by default. It is a collaboration trigger. Shared capability can support peer review and redundancy; complementary capability can close coverage gaps. Neither relationship grants exclusive ownership.

## 3. Relationship planes

| Plane | Relationship examples | Mutability |
|---|---|---|
| Structural anatomy | part_of, parent_of, child_of, depends_on | Changes only when source anatomy changes |
| Capability | has_capability, evidenced_by, validated_by | Evolves with source/version/performance evidence |
| Collaboration | overlaps_with, complements, collaborates_with, co_leads, validates | Dynamic and task-relevant |
| Assignment | leads, co_leads, contributes_to, assigned_as | Task/phase scoped and time bounded |

Structural relations must never be rewritten merely because task leadership changes.

## 4. Situational leadership resolution

For each task revision, the resolver evaluates requested capability and minimum proficiency, evidence strength and evidence references, historical reliability backed by evaluation evidence, domain fit, availability/capacity, priority, risk and complexity.

Default weights shift toward evidence and reliability for high-risk work. Explicit task weights must be non-negative and sum to 1.0. The resolver excludes unavailable, unproven and evidence-ineligible candidates from leadership. It does not manufacture capability claims.

The output is a ranked recommendation, not an invocation receipt. Identical graph, task and handoff inputs produce a deterministic decision.

## 5. Collaboration formation

Capability intersections generate overlaps_with relationships. Complementary matched capabilities generate complements relationships. Explicit registered relationships are preserved when both participants are relevant to the task.

The team is evaluated as a whole. One entity is not forced to own every required capability. Multiple contributors can jointly satisfy the task. Co-leads are allowed when the score gap falls within the task's configured margin.

## 6. Dynamic roles and leadership transfer

Roles are assigned per task and phase. One entity may hold multiple roles. Example roles include Lead Orchestrator, Co-Orchestrator, Domain Specialist, Technical Lead, Research Lead, Evaluator, Challenger, Integrator, Executor and Knowledge Contributor.

A proposed lead change is accepted only when a complete handoff references the previous decision, matches task scope digest and current context revision, states a transfer reason, and carries completed and pending work, open risks, decisions, artifacts and approval-state references.

If any required item is missing, stale or mismatched, the resolver retains the previous coordinator and reports TRANSFER_BLOCKED_CONTEXT_GAP. It does not silently switch leadership or discard state.

## 7. HSO outer routing compatibility

HSO remains the ecosystem control plane for dispatch, capability availability, dependency handling, authorization and execution. A legacy outer primary_owner field, where required by HSO, is only a dispatch-compatibility coordinator. It is not an exclusive owner of capability and does not define HSAR's internal task leadership.

This slice does not change HSO routing policies or workflow schemas. HSAR-SOM proposes internal leadership after routing; it cannot bypass an unavailable adapter or claim an unverified plugin invocation.

The six primary forensic spearheads in HSAR v0.3.0 remain an initial specialist cohort, not a closed leadership hierarchy. The existing specialist sequence remains a dependency-aware default, not a permanent command chain. Parallel work and phase-specific leadership are allowed when dependencies and evidence permit.

## 8. Governance boundary

HSAR-SOM assigns expertise and coordination roles only. It cannot grant credentials, repository permissions, runtime capabilities or approvals. It cannot merge, release, deploy, change rulesets, activate credentials or broaden autonomy. Existing action-specific governance and evidence requirements remain authoritative.

Every decision includes graph/task/handoff digests, scoring weights, candidate scores, collaboration relationships, task roles and governance state. Performance-derived reliability must link to evidence and be periodically recalibrated.

## 9. Implementation boundary

The first slice is a deterministic, offline, planning-only resolver with JSON Schema contracts, examples and unit tests. It does not call plugins or mutate external systems. Before operational use, populate the capability graph from canonical HSAR/source records, reconcile entity IDs and versions, verify evidence references, calibrate scoring against representative tasks, and integrate invocation receipts as a separate proof layer.

The accepted HSAR v0.3.0 contract is preserved. Adoption requires a later GOV-01 decision against an exact reviewed head SHA and its evidence.
