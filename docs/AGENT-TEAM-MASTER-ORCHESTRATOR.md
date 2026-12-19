# HSMART–HSO Agent Team Master Orchestrator

**Document ID:** HSO-PROPOSAL-ATMO-001  
**Version:** 1.0.0  
**Status:** PROPOSED_REGISTRATION / PACKAGE_CREATED / NOT_REGISTERED / NOT_LIVE_INTEGRATED  
**Authority:** GOV-01  
**HSO baseline inspected:** `838dc308dc033a47b708260c158799bb9b3a021f`  
**Notion design record:** https://app.notion.com/p/43699868397f8175afceccaffeca9adc  
**Private Plugin Creator package:** https://chatgpt.com/plugins/plugins_6b1f50acd5548191bc2740ace781d629  
**Plugin ID:** `plugins_6b1f50acd5548191bc2740ace781d629`  
**Release ID:** `splugrel_6b1f50af33888191be22c9b5b8b4e120`  
**Package version:** `0.1.0`  
**Package ZIP SHA-256:** `aa47f696b0d9dd3d7318ce3e84773c66072167c48cdb37bd6dc9020c6fa8ce59`

> This document is a proposal and metadata record only. It does not add a catalog identity, activate runtime dispatch, authorize a repository merge, create a canonical child source repository, or claim host integration.

## 1. Purpose

The Agent Team Master Orchestrator designs a minimum-viable AI agent team for one real business or operational use case. It produces a measurable mission, scope, use-case ranking, agent topology, responsibility matrix, contracts, reusable prompts, handoff schemas, dependency DAG, governance and security plan, runtime/tool selection, verification strategy, seven-day supervised pilot, deployment/change-management plan, and operational metrics.

Its north star is time to verified capability. Agent count, generated prompts, planned tools, and successful isolated components are not proxies for verified business value.

## 2. Architecture position

This is a **project/workload-level specialist**. It is not an ecosystem-level master orchestrator.

- HSMART remains the separate platform foundation and repository.
- HSO remains the ecosystem coordinator for capability identity/eligibility, route arbitration and cross-component governance.
- HACP (Hyperloop Autopilot) remains the single master orchestration and governance plane inside HSO, including canonical Action identity/state and the Action Ledger when implemented and available.
- This plugin owns workload-specific team architecture, agent contracts/prompts, handoff and DAG design, supervised pilot structure, and its acceptance blueprint.
- Plugin Agent Orchestrator retains agent-product lifecycle and runtime ownership.
- WSO retains reusable workflow, SOP and process architecture.
- SDO retains source engineering, tests, PR and release preparation.
- Evaluator Team and designated HSO/HSAR verifier roles retain independent evaluation and verification.
- GOV-01 remains the sole human approval authority for consequential operations.

**Invariant:** one ecosystem master plane, one canonical Action lifecycle, one human authority, federated specialists, and one primary owner per Work Package. The plugin must not create a second Action Ledger, capability registry, approval engine, policy system, audit lifecycle, roadmap state machine, or system-wide dispatcher.

## 3. Responsibility boundaries

| Domain | Owner | Plugin relationship |
|---|---|---|
| Platform foundation | HSMART | Consume explicit contracts; no implied source/repository merger |
| Ecosystem coordination and route arbitration | HSO | Submit team/route proposals; HSO decides eligibility and routing |
| Canonical Action, policy, approval, dispatch, recovery, audit, closure | HACP inside HSO | Reuse canonical Action ID and lifecycle; never mirror |
| Agent-product lifecycle/runtime | Plugin Agent Orchestrator | Delegate product lifecycle/runtime engineering |
| Workflow/SOP/process architecture | WSO | Delegate reusable workflow mechanics |
| Source engineering/release lifecycle | SDO | Receive only approved bounded implementation work |
| Forensic anatomy/source and evidence lineage | A.S.F.R.E.E / HSAR | Request technical forensics and lineage assurance |
| Independent quality judgement | Evaluator Team / verifier | Never self-accept critical outputs |
| Roadmap lifecycle | PRE / RPEDS | Consume roadmap state; no duplicate lifecycle |
| Human approval | GOV-01 | No agent or runtime may approve itself |

Domain-specific truth owners remain accountable for their domains. Coordination does not transfer decision ownership or authority.

## 4. Operating workflow

1. **Discovery:** collect up to five critical inputs, reusing known context; establish objective, beneficiaries, baseline, constraints and stop conditions.
2. **Use-case analysis:** compare candidate workflows using value, frequency, feasibility, access, repeatability, risk, human intervention and maintenance cost. Select one pilot.
3. **Blueprint:** propose the smallest capable team, one primary owner per Work Package, RACI, contracts, prompts, handoff, DAG, tools, memory, security and operations.
4. **Gate 1:** request blueprint approval. This approves design only.
5. **Gate 2:** produce exact-scope implementation request with Action ID, target, operations, base/head revision, scope/artifact digest, budget/limits, expiry, nonce and verification requirements. Proceed only after real GOV-01 approval.
6. **Implementation:** build inside approved scope, retain versioned artifacts, failures and CI evidence.
7. **Independent verification:** separate reviewer validates functional, negative, integration, regression, digest and actual-target checks.
8. **Gate 3:** request separate launch approval with verification report, release manifest, deployment target, rollback and residual risk.
9. **Deployment/host verification:** deploy only to the named authorized target and independently read back the deployed version and evidence.
10. **Operations:** monitor SLO, cost, latency, failures, human intervention, security, regression and business value.

Blueprint approval is not implementation authorization. Implementation approval is not launch approval. Green CI is not deployment permission.

## 5. Contract and evidence model

Every agent contract defines identity, role, objective, responsibility, input/output schema, allowed/forbidden operations, tool permissions, dependencies, data access, side effects, acceptance criteria, escalation, stop conditions, version and runtime compatibility.

Every handoff identifies `handoff_id`, canonical `action_id`, work package, producer/consumer, task, actual artifact reference and digest, open questions, confidence rationale, evidence, acceptance results, blockers, disposition (`READY`, `PARTIAL`, `BLOCKED`) and receiver acknowledgement.

A prompt is not a callable agent. A message is not a successful handoff. A mocked tool is not a live integration. A producer report is not independent verification.

## 6. Canonical state and HACP integration

When HACP is available, the plugin references its canonical Action ID, Action Ledger, policy, approval, dispatch, state, recovery, audit and closure. Work Package and agent identifiers remain subordinate references.

If HACP state/adapter access is unavailable, local tracking is `PLAN_ONLY` or `HOST_LOCAL_DRAFT`; it is not synchronized HSO state. Do not create a competing ledger.

A live adapter is a separate work package and must have a named identity/version, pinned source, exact endpoint/protocol, authentication audience/scopes, secret reference, network/egress policy, target allow-list, idempotency/retry contract, limits, trace/Action correlation, health checks, invocation receipts, independent target read-back, revocation and recovery behavior.

No MCP endpoint or credentials are specified by this proposal. No `mcp.json` endpoint is invented.

## 7. Governance and safety

Classify the actual operation:

- A0: read-only analysis/search/inspection within assigned permissions.
- A1: bounded, reversible local/sandbox edits with checkpoint and tests.
- A2: external or sensitive writes requiring explicit scoped approval.
- A3: deployment, production, authority/security change or critical/irreversible action; deny-by-default and separate explicit GOV-01 approval.

Approval must bind Action ID, target, operation, exact scope, artifact digest, base/head SHA where applicable, required CI/verification evidence, expiry, unique nonce, human identity and outcome. Any material change invalidates the approval. Silence, historical permission, previous success, prompt content or CI status is not approval.

The plugin cannot expand permissions, modify approval policy, issue its own approval, bypass independent verification, or authorize production.

## 8. Verification lifecycle

Use explicit evidence-backed states:

`PLANNED → IMPLEMENTED → TESTED → INDEPENDENTLY_VERIFIED → HOST_VERIFIED → OPERATIONAL`

Additional states: `BLOCKED`, `FAILED`, `REMEDIATION_REQUIRED`, `NOT_ATTEMPTED`, `NOT_APPLICABLE`.

- PLANNED: design exists.
- IMPLEMENTED: implementation exists and was inspected.
- TESTED: relevant tests ran and results were retained.
- INDEPENDENTLY_VERIFIED: separate reviewer confirms acceptance criteria.
- HOST_VERIFIED: intended host invocation and independently readable evidence exist.
- OPERATIONAL: adequate repeated/sustained operation meets declared SLO, safety and cost criteria.

Deployment is a separate release/environment fact. No transition is inferred from documentation, package creation, or a single successful test.

## 9. Seven-day supervised pilot

| Day | Focus | Exit evidence |
|---|---|---|
| 1 | Discovery/baseline | One use case, baseline, scope, constraints and measurable criteria |
| 2 | Architecture/contracts | Team, RACI, agent contracts, handoff and DAG |
| 3 | Agent construction | Versioned prompts and named host/model/runtime configuration |
| 4 | Tooling/memory | Scoped adapters, auth boundary and approved persistence |
| 5 | Security/failure testing | Negative, permission, recovery, idempotency and audit evidence |
| 6 | Supervised task | Real bounded execution, artifacts, handoffs and human intervention record |
| 7 | Acceptance/go-no-go | Independent evaluation, baseline comparison, cost and limitations |

This is proof-of-value, not production certification. A failed gate remains blocked.

## 10. Deployment and operations

The design requires separate development, staging and production environments; exact promotion criteria; version pinning for models/prompts/contracts/adapters/dependencies/runtimes/workflows/config/schemas; secret isolation, least privilege, expiry, rotation and revocation; CI/CD validation and independent acceptance; explicit launch approval; liveness/readiness/functional health checks; rollback/compensation; release history; trace correlation; redacted logs; alerts and scheduled operational reviews.

Metrics include task completion, first-pass acceptance, handoff success, error/retry/outcome-unknown rate, human intervention, cost per accepted task, end-to-end latency, regression and SLO attainment. Each metric requires numerator, denominator, sample size, time window and exclusions.

Observations are learning candidates, not automatically permanent memory, policy, prompts or reusable skills.

## 11. Package provenance and privacy boundary

The private USER-scoped Plugin Creator package is the canonical package identity at this checkpoint:

- Plugin ID: `plugins_6b1f50acd5548191bc2740ace781d629`
- Release ID: `splugrel_6b1f50af33888191be22c9b5b8b4e120`
- Version: `0.1.0`
- Visibility: `PRIVATE`
- ZIP SHA-256: `aa47f696b0d9dd3d7318ce3e84773c66072167c48cdb37bd6dc9020c6fa8ce59`

The HSO repository stores metadata and a private package pointer only. The private instruction body, schemas and reference content are not copied into this public parent repository. This preserves the repository's existing policy that private Plugin Creator packages remain private.

## 12. Current state and non-claims

| Item | State |
|---|---|
| Plugin Creator package | CREATED, USER/PRIVATE, v0.1.0 |
| Plugin source read-back | CONFIRMED; 13 files, no missing/size-limited source paths |
| HSO catalog registration | NOT_REGISTERED |
| Canonical child source repository | NOT_CREATED |
| HSO MCP/remote adapter | NOT_CONFIGURED |
| Live agent invocation | NOT_ATTEMPTED |
| Intended-host verification | NOT_ATTEMPTED |
| Deployment | NOT_DEPLOYED |
| Operational status | NOT_ASSESSED |

## 13. Registration and implementation gates

Do not add this identity to `catalog/plugins.json` until canonical ownership, package/source lineage, eligibility, routing, source rights, host adapter evidence, CI, independent review and GOV-01 disposition have been reconciled.

Recommended sequence:
1. Read-only source/catalog/HSAR/HACP identity reconciliation.
2. Adapter and security contract proposal.
3. Package provenance, version and private-source rights record.
4. Exact file-level registration packet with Action ID, base/head, scope digest, tests and approval request.
5. One-host, one-skill synthetic sandbox invocation pilot.
6. Independent acceptance, negative/regression tests and read-back.
7. Separate launch approval and operational readiness review.

This sequence is a proposal, not an authorization to mutate the registry, configure credentials, activate the adapter, merge or deploy.

## 14. Source references

- [HACP architecture](../architecture/HACP-ARCHITECTURE.md)
- [Super-Orchestrator Control Plane](../architecture/SUPER-ORCHESTRATOR-CONTROL-PLANE.md)
- [HSO Super-Orchestrator Runtime](HSO-SUPER-ORCHESTRATOR-RUNTIME.md)
- [Plugin Positioning](../architecture/PLUGIN-POSITIONING.md)
- [HACP implementation roadmap](HACP-IMPLEMENTATION-ROADMAP.md)
- [Notion full architecture and operations record](https://app.notion.com/p/43699868397f8175afceccaffeca9adc)
- [Private Plugin Creator package](https://chatgpt.com/plugins/plugins_6b1f50acd5548191bc2740ace781d629)
