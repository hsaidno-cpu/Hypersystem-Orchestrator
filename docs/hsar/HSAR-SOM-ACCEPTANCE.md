# HSAR-SOM implementation and verification record

**Status:** Draft acceptance plan. Do not treat as accepted operational behavior until exact-head CI and GOV-01 review pass.

## Scope

Adds a standalone, planning-only capability graph resolver. It does not replace HSO routing, invoke plugins, mutate external systems, change component identities, alter accepted HSAR v0.3.0, write to Notion/Supabase, merge, release or deploy.

## Acceptance gates

| Gate | Required proof | State before exact-head CI |
|---|---|---|
| SOM-01 | JSON Schema validation for graph, task and handoff | NOT_RUN |
| SOM-02 | Context-dependent leadership selection | NOT_RUN |
| SOM-03 | Skill/subskill leadership eligibility | NOT_RUN |
| SOM-04 | Capability overlap collaboration trigger | NOT_RUN |
| SOM-05 | Capability complementarity collaboration trigger | NOT_RUN |
| SOM-06 | Multi-lead and multi-role assignment | NOT_RUN |
| SOM-07 | Risk/priority weight adaptation | NOT_RUN |
| SOM-08 | Missing/stale/mismatched handoff blocks transfer | NOT_RUN |
| SOM-09 | Complete handoff preserves work, risks, decisions, artifacts and approval references | NOT_RUN |
| SOM-10 | Resolver never grants execution authorization or changes governance state | NOT_RUN |
| SOM-11 | Deterministic replay and offline operation | NOT_RUN |
| SOM-12 | Decision receipt validates and binds graph/task/handoff digests | NOT_RUN |

## Required exact-head closeout

Record base SHA, exact head SHA, branch, PR, changed files, CI run IDs, test output, artifacts, limitations, unresolved risks and requested GOV-01 decision. Keep the PR in draft. No merge, deployment, ruleset or autonomy change is authorized by this proposal.

## Operational readiness gap

A passing unit suite validates the reference algorithm, not the truth of live capability profiles. Before operational routing, populate the graph from canonical component/source records, independently validate evidence references and proficiency, calibrate reliability from evaluation outcomes, and prove invocation through distinct host receipts.
