# ECIG — Architecture, Interchange Contracts & Progressive Roadmap

**Document ID:** HSO-ECIG-ARCH-001  
**Version:** 0.1.0-DRAFT  
**Status:** PROPOSAL / NOT APPROVED / IMPLEMENTATION OPEN  
**Prepared:** 30 December 2026  
**Source baseline:** main at 4917b69e676b29a1d5b4d81a847183243232d328  
**Related PRD:** [ECIG-PRD-001 in Notion](https://app.notion.com/p/44699868397f813e82dedd04fed84fd8)

## 1. Purpose and decision

External Capability Interchange Gateway (ECIG) is a provider-neutral boundary for inspecting, quarantining, normalizing, mapping, assessing, packaging, importing and exporting heterogeneous capability artifacts. Skills are one artifact family, not the interchange model.

Progressively supported families: skill packages, MCP descriptors, API contracts, workflow definitions, agent descriptors, SDK/CLI/library metadata, knowledge packages, model-tool descriptors, multimodal descriptors and composite packages.

Implement ECIG as an HSO-owned interchange boundary that reuses HSO package, compatibility, distribution and platform-adapter contracts. Do not create a second registry, installer, orchestrator, policy engine, scheduler or Action Ledger.

## 2. Ownership and hard boundaries

| System | Canonical ownership | ECIG relationship |
|---|---|---|
| HSO | Ecosystem orchestration, capability eligibility, routing and distribution policy | Owns interchange boundary and downstream eligibility |
| HACP | Sole policy, approval, Action identity/state, bounded dispatch, execution lifecycle and verification | ECIG cannot bypass or duplicate it |
| HSAR | Capability identity, anatomy, component relationships and lineage | Receives identity/lineage evidence through governed path |
| HSMART | Foundational architecture, synchronization and platform contracts | Federated collaborator; remains separate |
| BIM-SALABIM SYSDEV | Engineering context, requirement-to-WP, sandbox, verification and evidence | Consumes HSO contracts; not a provider-specific orchestrator |
| PRE/RPEDS | Roadmap, milestones and stage evaluation | Owns roadmap progression, not operational Action state |
| GitHub | Code, commits, PRs, CI and releases | Engineering source of truth |
| Notion / CEKES | PRDs, architecture and evidence references | Documentation/evidence projection only |

The interchange contract describes requested permissions; it does not grant them. Compatibility does not confer eligibility. A receipt does not mark a capability VERIFIED. Handoff is not registration or activation.

## 3. Reuse before build

Existing HSO constructs to reuse:
- contracts/plugin-package.schema.json
- contracts/plugin-compatibility.schema.json
- catalog/distribution-registry.json
- catalog/platform-registry.json
- docs/PLUGIN-DESCRIPTOR-STANDARD.md
- docs/DISTRIBUTION-ARCHITECTURE.md
- docs/PLATFORM-ADAPTER-MATRIX.md
- docs/COMPATIBILITY-AND-TEST-PLAN.md
- docs/HSO-AGENT-REGISTRY-FOUNDATION.md

ECIG adds transfer-specific contracts and evidence while retaining existing canonical owners. The private prototype's local interchange envelope is provisional and is not a substitute for the HSO canonical package schema.

## 4. Import and export lifecycle

**Import:** DISCOVERED → INSPECTED → ACQUIRED → QUARANTINED → PARSED → NORMALIZED → MAPPED → ASSESSED → CONFORMANCE_PLANNED → CONFORMANCE_TESTED → REVIEW_READY.

**Export:** resolve exact HSO identity/version → verify source ownership and rights → select target format/adapter → project approved interface only → apply allowlist and secret/authority exclusions → build reproducible package → validate output → issue export receipt.

Unknown provenance, rights, permissions, semantics, target support or evidence fail closed. No imported code, skill, agent or workflow executes in the initial interchange stage.

## 5. Compatibility dispositions

FULLY_COMPATIBLE, COMPATIBLE_WITH_ADAPTATION, PARTIALLY_COMPATIBLE, DEPENDENCY_CONSTRAINED, POLICY_RESTRICTED, UNVERIFIABLE, INCOMPATIBLE.

Classification is specific to artifact version, adapter version, target host/version, contract version, permission scope and evidence. A package-level label must not hide feature-level gaps. Semantic changes, error behavior changes or privilege changes require mapping/loss reports and regression tests.

## 6. Transfer contracts

- ecig-interchange-manifest.schema.json: stable identity, exact source/revision/digest, artifact inventory, interface, dependencies, declarative permission scopes, rights evidence, security state, compatibility and interchange lifecycle.
- ecig-interchange-receipt.schema.json: operation, disposition, source digest, checks, artifact outputs, permitted local side effects and explicit non-claims about authorization, execution, registry write and verification.
- ecig-format-adapter.schema.json: supported formats, mapping profile, execution mode, declarative permission requirements, conformance A0–A6 and lifecycle support.

These are transfer contracts, not replacements for HSO plugin package and compatibility schemas. They prohibit authority transfer and prevent a receipt from asserting HSO authorization or verification.

## 7. SYSDEV and HSAR 9E integration

SYSDEV six capability groups:
1. Intelligent Project & Repository Context Compiler: exact repository/source context and digest.
2. Requirement-to-Workpackage Compiler: requirement traceability, dependency graph and acceptance oracles.
3. Adaptive Engineering Execution Sandbox: isolated parser/adapter/hostile-fixture tests.
4. Adaptive Verification & Regression Engine: schema, security, compatibility and regression verification.
5. Engineering Evidence & Review Workbench: claim-evidence matrix, defect and residual-risk records.
6. Event-Driven Engineering Synchronization: later invalidation/reconciliation events without new authority state.

HSAR 9E must be reported independently: E1 Effective, E2 Efficient, E3 Executable, E4 Evaluative, E5 Evolutionary, E6 Ethical, E7 Evidentiary, E8 Explainable and E9 Enduring. Critical authorization, rights, privacy, safety, integrity and evidence failures are non-compensable hard gates. NOT_MEASURED is not PASS.

## 8. Progressive maturity milestones (KM-0 to Finish)

KM labels are provisional ECIG roadmap labels, not a new PRE/RPEDS or HSO state machine.

| Milestone | Goal | Exit benchmark | Dependency |
|---|---|---|---|
| KM-0 Baseline & Authority Freeze | Freeze source SHA, scope, owners, contracts and threat boundary | Exact baseline and non-duplication review; 9E applicability; no unresolved authority conflict | Initial source audit |
| KM-1 Capability & Source Inventory | Inventory artifact families, source owners, rights, versions and overlaps | Every requested family classified supported/unsupported/deferred; unknowns explicit | KM-0 |
| KM-2 Canonical Interchange Contract | Freeze request, manifest, receipt and adapter contracts | Schema and semantic tests; zero duplicate registry/ledger authority | KM-1 |
| KM-3 Safe Read-only Interchange | Harden inspect, quarantine, static parse and deterministic export | Hostile archive corpus safely rejected; deterministic export; no execution | KM-2 |
| KM-4 Contract Mapping & Compatibility | Map skills, MCP and API contracts; report semantic loss | 100% fields mapped or explicitly UNKNOWN/UNSUPPORTED; permission mismatch always denied | KM-2, KM-3 |
| KM-5 Security, Rights & Conformance | Add rights, dependency, secret, privacy and adversarial checks | Zero false accepts in frozen mandatory negative corpus; unknown rights block export | KM-3, KM-4 |
| KM-6 Governed HSO Integration | Hand off receipts to existing HSO/HSAR/HACP paths | No parallel registry; HSO read-back digest match; no unauthorized enablement | HACP prerequisites |
| KM-7 Controlled Vertical Slice | Prove one end-to-end read-only source-to-HSO handoff | Named-host exact-SHA receipt, positive/negative cases, independent read-back | KM-6 |
| KM-8 Adapter Expansion | Add provider/host adapters only where demand and value are proven | Applicable A0–A6 conformance; no silent unsupported features; rollback | KM-7 |
| KM-9 Operational Resilience | Add recovery, monitoring, maintenance, retention and deprecation | Recovery/restore receipts; measured SLO/RPO/RTO where claimed; named owners | KM-8 |
| Finish — Release & Acceptance | Freeze source, scope, SBOM, tests, evidence, risks and rollback; independent review and GOV-01 decision | All 9E hard gates; exact-head CI pass; separate review/approval records; exact GOV-01 binding | KM-9 |

Stop or hold when identity, rights, source, permissions, target or evidence is unknown; semantic preservation fails; export may include secrets or restricted authority; or HSO/HACP execution prerequisites remain unproven.

## 9. Proposed benchmarks (all NOT_RUN)

| ID | Proposed benchmark | Target |
|---|---|---|
| BM-01 | 100 representative manifests and mapping coverage | 100% required fields mapped or explicitly UNKNOWN/UNSUPPORTED; zero silent drops |
| BM-02 | At least 30 hostile archive fixtures | 100% mandatory unsafe fixtures rejected; zero writes outside boundary |
| BM-03 | 10 repeated exports of same normalized input/config/toolchain | 10/10 identical normalized package digests |
| BM-04 | Privilege escalation and policy-negative corpus | 100% over-scoped requests denied |
| BM-05 | Unknown/restricted rights fixtures | 100% relevant exports held or blocked |
| BM-06 | Adapter schema/behavior corpus | 100% required contract fixtures pass; unsupported features never silently assumed |
| BM-07 | Frozen adversarial false-accept corpus | Zero false accepts in corpus; publish coverage and residual risk |
| BM-08 | 10 MB / 500-file inspection on named reference host | p95 < 5 seconds |
| BM-09 | 50 MB / 1,000-file quarantine/export on named reference host | p95 < 30 seconds |
| BM-10 | Same reference workload memory telemetry | Peak RSS < 250 MB |
| BM-11 | Known secret fixtures | Zero known secret fixtures pass configured blocking rule; heuristic limits disclosed |
| BM-12 | Matched baseline vs ECIG workflow | Target ≥ 20% TTV-C reduction after baseline, without security/quality regression |
| BM-13 | Failure/restart/recovery exercise | Truthful partial/failed/recovered state; no false completion or duplicate side effect |

Targets are hypotheses until host profile, corpus, sample size, toolchain, timeouts and telemetry are frozen.

## 10. Conformance and release gates

Platform conformance uses A0 contract, A1 package conversion, A2 auth/policy, A3 host activation, A4 invocation, A5 lifecycle, A6 isolation. HSO compatibility uses existing C0–C5. CI schema tests cannot be reused as host/runtime proof. Static, sandbox, host activation, runtime and production states remain distinct.

Release requires source/license/provenance checks; exact SHA and scope; positive, negative, adversarial and regression tests; security/rights review; independent review; rollback; and explicit GOV-01 authorization where required. No merge, deploy, credentials, policy/permission change or autonomy increase is implied.

## 11. Public/private boundary and prototype

A private Plugin Creator v0.1.0 prototype exists as a local MCP stdio workbench with five tools: package inspection, quarantine import, manifest validation, compatibility triage and allowlisted export. Authoring-time unit tests reported 14/14 pass and MCP stdio tools/list/call smoke test passed. Host activation, remote hosting, production hardening, legal clearance, publisher signature, HSO schema adoption, HSAR registration and HACP authorization remain NOT_RUN or NOT_ESTABLISHED.

Do not copy private plugin instructions, credentials or restricted source bodies into this public parent repository. This PR adds public-safe architecture and contracts only. The private package remains independently maintained.

## 12. Evidence and current status

- Source baseline observed: main SHA 4917b69e676b29a1d5b4d81a847183243232d328.
- Repository status at review time: two Vercel contexts succeeded and two failed (hyper-orchestrator-host and evaluator-team-runner). This is not a green baseline.
- HSO distribution architecture describes a static eligibility registry and plan-only resolver; no production installer or remote MCP gateway is claimed.
- Existing adapter matrix keeps most remote host activation/runtime states NOT_RUN.
- ECIG PRD: https://app.notion.com/p/44699868397f813e82dedd04fed84fd8

**Disposition:** architecture and contracts proposal only. No claim of ECIG production gateway, host runtime, HSO runtime authorization, or independent acceptance.
