# Advanced Learning Work Packages

**Document ID:** HSO-ADVLEARN-WP-001  
**Version:** 0.1.0  
**Status:** PROPOSED / NOT RATIFIED

| WP | Title | Deliverables | Acceptance evidence | Dependency |
|---|---|---|---|---|
| WP-00 | Baseline, authority, source freeze | exact source pins, owners, authority boundary, threat/scope boundary | reproducible baseline; explicit unknowns; no duplicate authority | none |
| WP-01 | Source and capability reconciliation | full inventories, package IDs, version/source/rights mapping | every record traced to exact source; no inferred identity; all gaps classified | WP-00 |
| WP-02 | Canonical contracts | versioned schemas for learning request, knowledge node/edge, learning plan, evidence, assessment, consent/state references | schema + semantic positive/negative tests; deterministic canonicalization | WP-01 |
| WP-03 | Knowledge model and graph | concept/prerequisite graph, provenance, confidence, uncertainty and contradiction relations | cycle handling; edge provenance; no unbounded inference; explainable path | WP-02 |
| WP-04 | Learning workflow composition | Cortex/PBCA/GrowthForge handoff contracts and router decision table | deterministic route tests; domain boundary tests; HSO/HACP-only authority | WP-02, WP-03 |
| WP-05 | Assessment and transfer evidence | assessment plans, practice tasks, rubric, evaluator dossier, transfer result | evidence-bound assessment; counterevidence; evaluator separation | WP-03, WP-04 |
| WP-06 | Privacy and learner-state decision | stateless baseline; consent model; persistent-state decision record; retention/export/delete controls | data minimization; explicit consent; access and deletion tests | WP-02, WP-05 |
| WP-07 | Validator and negative corpus | contract validator, provenance validator, route validator, fixture corpus | fail-closed results; mutation tests; regression coverage | WP-02–WP-06 |
| WP-08 | Controlled vertical slice | one bounded non-production end-to-end learning case | named host/runtime, exact receipt, target read-back, recovery tests | WP-07; HACP prerequisites |
| WP-09 | Independent 9E and release readiness | evidence package, independent 9E review, residual risk, release recommendation | hard gates pass, independent sign-off, separate GOV-01 decision | WP-08 |

## Execution rules

1. Work packages are not operational Actions and must not be used as a second Action ledger.
2. PRE/RPEDS records roadmap progression; HSO/HACP records operational Action state.
3. A blocked or deferred WP retains reusable evidence and value, but does not advance.
4. Later work cannot compensate for a failed earlier authority, source, safety, rights, or evidence gate.
5. A mock or local fixture is never described as named-host or production verification.
6. Every state transition is tied to exact artifacts, versions, tests, receipts, and decision history.

## Proposed lifecycle

`PLANNED → READY → IN_PROGRESS → BLOCKED / REVIEW → ACCEPTED / REJECTED / DEFERRED`

This is a WP lifecycle proposal only. The canonical PRE/RPEDS model must be reconciled before it is adopted.
