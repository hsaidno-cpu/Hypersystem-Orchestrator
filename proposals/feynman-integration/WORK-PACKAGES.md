# Feynman Integration Work Packages

**Document type:** Proposed integration specification  
**Version:** 0.1.0  
**Assessment date:** 2026-12-08  
**Control repository:** hsaidno-cpu/Hypersystem-Orchestrator  
**Proposal base SHA:** bab0665e817487f68274cb6dc93b15be6bef9440  
**Upstream:** Companion-Inc/feynman  
**Upstream pin:** v0.5.80 / 334e3265291e200bff927f5408c9a44370b9b9ef  
**Decision:** ADOPT AS EXTERNAL SPECIALIST, SUBJECT TO ASSURANCE  
**Governance:** PROPOSED. This document does not authorize installation, invocation, registry promotion, deployment or merger.

## 1. Executive definition

Feynman is proposed as an external Scientific Research Intelligence specialist. HSO owns request validation, task routing, permission enforcement, invocation, execution receipts and artifact custody. HSMART remains a separate epistemic authority for knowledge acceptance and capability evolution through ECDS and the canonical 9E framework.

Feynman may discover sources, synthesize research and propose claim-to-source relationships. Its output remains candidate evidence until independently checked and accepted through the appropriate HSO verification and HSMART epistemic gates.

Feynman is not:
- an HSMART foundation service;
- an HSO policy, authorization or approval authority;
- an independent evidence-certification authority;
- a direct writer to HSMART or HSO source repositories;
- a replacement for HSAR, ECDS, 9E, HACP or the Evidence Factory.

## 2. Architecture and system boundaries

### 2.1 Target topology

1. **HSMART — epistemic governance and direction.** ECDS governs source intake, epistemic status, claim evaluation, contradiction handling, freshness and conditions for knowledge/capability promotion. The canonical 9E contract remains authoritative. This integration maps to it without redefining its dimensions.
2. **HSO/HACP — orchestration and control.** HSO validates a request, resolves the approved capability, creates an Action ID, enforces policy, records the action ledger, invokes the adapter and stores evidence references.
3. **HSO-Feynman Adapter — isolated specialist boundary.** A separately versioned HSO-owned adapter exposes stable HSO contracts and must not depend directly on Pi runtime APIs.
4. **Feynman — upstream research engine.** Feynman runs as a pinned external CLI/runtime in an isolated process. Its bundled researcher, verifier, reviewer and writer agents are internal workflow roles, not HSO authorities.
5. **Evidence Factory — integrity and verification.** It normalizes outputs, hashes artifacts, validates provenance, checks citations and claims, runs independent evaluation and produces verification receipts.
6. **Governed knowledge intake.** HSO prepares accepted evidence for HSMART ECDS and HSAR. HSMART and HSO remain separate authorities; no shared write access or assumed merger is introduced.

### 2.2 Critical MCP interface clarification

Upstream documents MCP server configuration through Feynman's user-level Pi configuration. The Feynman CLI forwards its MCP configuration command path to Pi. That is evidence of a configurable MCP client surface, not proof that upstream Feynman exposes a dedicated MCP server endpoint callable by HSO.

Therefore:
- HSO must not assume that Feynman itself is an MCP server.
- The initial integration boundary should invoke the pinned Feynman CLI through a controlled subprocess contract.
- HSO may expose a narrow adapter tool to its own host/control plane if required.
- Optional MCP servers configured inside Feynman are separate dependencies. Each must be inventoried, pinned, allowlisted and approved before use.
- Feynman receives no HSO write tools, repository credentials, deployment credentials or unrestricted host tools.
- Feynman's RPC mode is not considered an accepted research invocation protocol until a task-level contract and real host invocation are proven. The upstream RPC check currently demonstrates command discovery/load behavior, not HSO research task execution.

### 2.3 Non-negotiable boundaries

- HSMART and HSO remain distinct systems.
- HSO owns orchestration and operational receipts; HSMART ECDS owns epistemic direction and knowledge acceptance.
- HSAR records anatomy, ownership, interfaces and evidence. A candidate record does not create a runtime route.
- Feynman's own verifier output is not independent verification by itself.
- Feynman has no write permission to source repositories, HSMART databases, HSO catalogs, deployment systems, secrets or governance.
- HSO execution policy remains default-deny. A Feynman action must be explicitly registered and narrowly scoped before host invocation.
- Each invocation records Action ID, exact source revision, adapter revision, request digest, bounded permission scope, expiry/timeout and execution receipt.
- No merge, deployment, registry promotion, credential provisioning, distribution-rights change or autonomy increase follows automatically from work-package completion.

## 3. Candidate identity and capability decomposition

**Proposed HSAR Candidate ID:** hsar-research-intelligence-feynman  
**Candidate record:** hsar-candidate.json

The capabilities below are documented candidates inferred from upstream behavior. They are not runtime-verified HSO capabilities.

| Capability ID | Upstream surface | Proposed owner | Input | Expected output | Acceptance focus |
|---|---|---|---|---|---|
| scientific-literature-discovery | lit, deepresearch | HSO Research Intelligence | Question, domain, date window, source constraints | Literature map, bibliography, provenance | Relevant sources found; canonical metadata and URLs resolve |
| parallel-research | Researcher/reviewer/writer/verifier subagents | HSO dispatcher | Bounded plan and independent subtasks | Subtask artifacts and reconciled synthesis | Every subtask has a receipt; no silent omission |
| citation-verification | Feynman verifier workflow | HSO Evidence Verification | Claim set and cited sources | Citation and source-check findings | Citation resolves and support strength is assessed independently |
| paper-review | review | HSO Research Intelligence | Paper or draft | Structured critique and revision findings | Findings trace to text and evidence; review is not acceptance |
| repository-claim-audit | audit | HSO Source Assurance | Read-only source snapshot and claims | Claim-to-source/code comparison | Exact source commit and path; no repository write access |
| research-replication-planning | replicate | HSO Research Intelligence | Paper, method, data and compute constraints | Replication protocol and resource requirements | Plan declares missing data, dependencies and compute |
| research-synthesis | deepresearch, lit, compare, draft | HSO Research Intelligence | Accepted source set and question | Synthesis and provenance artifacts | Claims link to sources, counterevidence and uncertainty labels |
| benchmark-driven-autoresearch | autoresearch | HSO Experimentation boundary; inactive initially | Explicit benchmark, metric, budget and sandbox | Bounded experiment log and result artifacts | Explicit environment, resource cap, stop condition and human approval |

The proposed owner coordinates work and accountability. It does not grant Feynman an authority role.

## 4. Contract design

### 4.1 Research request contract

The adapter must accept a versioned JSON request containing at least:

- schema_version;
- request_id and HSO action_id;
- task_type from a fixed allowlist;
- research_question or claim_set;
- scope: date window, domain, source allowlist/denylist and jurisdiction where applicable;
- requested output format and expected artifact types;
- citations_required and provenance_required;
- runtime_timeout_seconds and maximum tool/model budget;
- maximum result size and allowed artifact workspace;
- approval_receipt reference when policy requires approval.

Reject unknown task types, arbitrary executable paths, shell fragments, unbounded URLs, arbitrary environment variables, arbitrary MCP server definitions and unbounded filesystem paths. User-supplied prompt content is data, not adapter control instructions.

### 4.2 Normalized result contract

The adapter returns a versioned object containing:

- schema_version, request_id and action_id;
- upstream repository, release, exact commit and runtime version;
- adapter version and adapter source SHA;
- execution status and bounded error category;
- start/end timestamps and duration;
- summary and structured claims;
- source records with stable URI, DOI or repository identifiers where available;
- claim-to-source links and support classifications;
- artifacts with relative path, media type, byte length and SHA-256;
- provenance sidecar location and digest;
- warnings, limitations, stale-source flags and unresolved items.

A successful process exit is not equivalent to a verified research result.

### 4.3 Claim/evidence vocabulary

At minimum, claim review must support:
- SUPPORTED;
- PARTIALLY_SUPPORTED;
- CONTRADICTED;
- UNVERIFIED;
- INFERRED;
- STALE;
- NOT_APPLICABLE.

Source identity, source accessibility, citation correctness, claim support and reproducibility are separate checks. A valid DOI does not prove that the cited source supports the claim.

### 4.4 Execution receipt

Every invocation records:
- Action ID and request digest;
- approval ID and scope digest where required;
- HSO policy decision and adapter source SHA;
- upstream Feynman commit, release and package integrity;
- sanitized command profile and environment allowlist identifier;
- runtime/host identity;
- start/end, exit code, timeout/cancellation state;
- artifact digests and provenance digest;
- log digest and error category;
- independent verification state and read-back reference.

Secrets, bearer tokens, raw credentials, full prompts and private document contents must not be placed in ordinary execution logs.

## 5. Work packages

### FEYNMAN-WP-01 — Source Assurance

**Priority:** FIRST  
**Purpose:** establish upstream identity, provenance, rights, dependency and installation suitability before HSO installs or executes Feynman.

**Work:**
1. Inventory the canonical Git repository, release, package, installer assets, workflows, tests, runtime guards and MCP/configuration surfaces.
2. Pin immutable commit, exact release/tag, package version, package integrity and relevant release-asset digests.
3. Verify source commit signature and release-to-source-to-package provenance.
4. Review the direct MIT license and all transitive dependency license/notice obligations.
5. Generate a machine-readable SBOM and dependency graph from the exact pinned package/lockfile.
6. Run an independent vulnerability scan; inspect all upstream allowlisted advisories and exceptions.
7. Review dependency lifecycle scripts, bundled executables, installer scripts, network behavior, filesystem writes and child-process behavior.
8. Review MCP configuration semantics and define the deny-by-default server/tool policy.
9. Audit telemetry fields, destinations, default state, opt-out behavior, error handling and path redaction.
10. Assess reproducible installation and consumer verification across supported operating systems and Node versions.

**Outputs:** Source Assurance Report; pinned source manifest; SBOM and license inventory; vulnerability report and exception register; installer/runtime/MCP/telemetry assessment; source-to-artifact provenance evidence; explicit blockers and acceptance decisions.

**Exit criteria:**
- Exact source, release and package identities are pinned.
- Source-to-artifact provenance is independently checked or the residual gap is explicitly accepted.
- License and dependency records are complete enough to decide distribution eligibility.
- All security advisories, install scripts and runtime risks have a tested remediation or bounded, documented risk acceptance.
- MCP, telemetry, filesystem and network permissions are specified and enforced by an isolated test harness.
- Installation is reproducible in the HSO test environment.
- No unresolved P0/P1 security, provenance or rights blocker remains without explicit disposition.

**Current state:** PARTIAL. Installation and activation remain blocked.

### FEYNMAN-WP-02 — Architecture & Capability Mapping

**Purpose:** define exactly which Feynman workflows HSO may call, why they are useful and what contract/evidence each workflow must produce.

**Work:**
1. Decompose advertised Feynman workflows, agents, tools, source providers and artifact types.
2. Map workflow steps and dependencies, permissions, side effects, rate limits and failure modes.
3. Map each candidate capability to one primary HSAR owner and identify overlap with existing HSO specialists.
4. Map source intake, claim evaluation and knowledge freshness to ECDS interfaces without transferring ECDS authority.
5. Map capability evaluation and evolution to the canonical 9E contract. Do not invent or rename 9E dimensions in this integration.
6. Map required inputs, normalized outputs, artifact schemas, provenance and execution receipts.
7. Perform gap/overlap analysis and record explicit non-goals.
8. Define capability-specific acceptance tests and measurable thresholds before implementation.

**Outputs:** Feynman Capability Integration Specification; workflow/dependency graph; interface matrix; capability ownership map; 9E/ECDS/HSAR crosswalk; acceptance test plan.

**Exit criteria:** every candidate capability has a named owner, versioned contract, validated input/output schema, permission boundary, dependency map, measurable acceptance test and explicit fallback/unavailable behavior. Overlaps are resolved through ownership and routing, not duplicated capability claims.

### FEYNMAN-WP-03 — HSO Research Adapter

**Purpose:** build an HSO-owned adapter independent of Pi runtime APIs and hide upstream implementation details behind a stable contract.

**Work:**
1. Implement request validation and task allowlisting.
2. Implement a request-scoped dispatcher to a pinned Feynman CLI process.
3. Use argv arrays, never shell interpolation; control working directory, process environment, timeouts, output limits and cancellation.
4. Normalize outputs into HSO research-result, claim, source and artifact schemas.
5. Parse Feynman provenance sidecars and preserve raw upstream artifacts.
6. Generate source/artifact manifests and SHA-256 digests.
7. Implement structured error mapping, retry rules, timeout and unknown-outcome handling.
8. Generate an HSO execution receipt and link it to the Action Ledger.
9. Add tests for contracts, malformed inputs, path escape, injection, timeout, partial output and failure recovery.

**Outputs:** HSO-Feynman Adapter; schemas; descriptor; tests; provenance mapping; artifact manifest generator; execution receipt implementation.

**Exit criteria:** adapter contract tests pass; each request is bounded and traceable; malformed/out-of-scope requests fail closed; output schemas validate; receipts can be read back; adapter does not require direct Pi runtime imports. Unit/mock tests do not count as host invocation evidence.

### FEYNMAN-WP-04 — Controlled Host Activation

**Purpose:** prove HSO can invoke the adapter and Feynman in a named, isolated host under explicit policy.

**Work:**
1. Use an isolated container/runtime and ephemeral per-run Feynman home/session directory.
2. Pin Node and package versions; verify package integrity before launch.
3. Inject only the required model-provider secret into the child process; do not inherit the full HSO environment.
4. Disable telemetry by default for HSO-controlled runs and verify no telemetry event is emitted.
5. Disable arbitrary user-installed Pi packages and unapproved MCP server configurations.
6. Restrict filesystem access to the per-run workspace; mount source repositories read-only where needed.
7. Apply network egress allowlists, request budgets, timeouts, output-size and concurrency limits.
8. Register a narrowly scoped HACP policy action; retain default deny and approval-required behavior.
9. Add kill switch, cancellation propagation, child-process cleanup and uncertain-outcome handling.
10. Perform one real invocation using a harmless bounded research task; capture logs, receipts and artifact read-back.

**Outputs:** Host Activation Evidence; runtime profile; policy/approval evidence; invocation receipt; cancellation/kill evidence; host compatibility record.

**Exit criteria:** a real HSO-originated invocation succeeds; exact host and source are recorded; permission and egress boundaries are proven; telemetry is off; cancellation and stop controls work; artifacts and receipts can be independently read back. Mock invocation is insufficient.

### FEYNMAN-WP-05 — Evidence & Research Verification

**Purpose:** prove reliability and traceability of research outputs rather than trusting a polished synthesis.

**Work:**
1. Resolve every citation to canonical publication, DOI, arXiv record, repository or stable source URL.
2. Map every material claim to the exact supporting source and passage/section/table/code path where available.
3. Distinguish direct evidence, inference, opinion, disagreement and missing evidence.
4. Hash every source snapshot and produced artifact; retain raw artifacts and provenance sidecars.
5. Run a verifier independent of the Feynman run and not merely another subagent sharing the same model/session.
6. Check reproducibility of selected quantitative or code-backed claims using recorded scripts, inputs, environment and logs.
7. Run negative tests: fabricated DOI, wrong title/author, inaccessible source, citation not supporting claim, contradictory sources, stale paper, changed repository SHA, injected prompt in source document, malformed provenance and missing artifact.
8. Detect stale evidence and schedule re-evaluation according to source type and domain.
9. Record evaluator version, rubric, decision, disagreements and residual uncertainty.

**Outputs:** Evidence Verification Report; claim-source matrix; reproducibility package; adversarial test results; artifact digest manifest; stale-evidence register.

**Exit criteria:** every delivered material claim has a traceable status; every citation is checked; artifact digests verify; independent evaluation is recorded; negative tests reject unsupported claims; reproducibility is demonstrated wherever claimed. Unresolved output remains UNVERIFIED.

### FEYNMAN-WP-06 — ECDS & HSAR Integration

**Purpose:** connect verified research evidence to governed knowledge and capability evolution without bypassing epistemic or operational gates.

**Work:**
1. Design an ECDS intake envelope carrying source identity, claim set, provenance, confidence, contradiction and freshness metadata.
2. Register Feynman as a proposed HSAR component only after source/architecture evidence is sufficient; keep candidate and accepted records distinct.
3. Map component, capability, source, tool, workflow, artifact and invocation edges into the Evidence-Bound Capability Graph.
4. Link research outputs to the canonical 9E evaluation pipeline and record reuse/compose/integrate/extend/build decisions only after evaluation.
5. Implement knowledge freshness, source revision detection, retraction/correction handling and re-verification triggers.
6. Define a governed handoff from HSO to HSMART; no direct Feynman write to ECDS or HSAR.
7. Keep HSMART and HSO records separate and reconcile only through versioned interfaces and recorded decisions.

**Outputs:** Governed Research-to-Capability Pipeline; ECDS intake schema; HSAR candidate/accepted record mapping; evidence graph mapping; freshness policy; handoff receipts.

**Exit criteria:** only evidence passing WP-05 can enter the governed promotion path; every promoted knowledge/capability node has source lineage and verification references; ECDS and 9E gates are enforced; human approval is present wherever required; no undocumented cross-system write or authority transfer occurs.

## 6. Dependency graph and gates

Recommended sequence:

**WP-01 → WP-02 → WP-03 → WP-04 → WP-05 → WP-06**

WP-02 may perform documentation-only analysis in parallel with WP-01. It cannot authorize installation or execution. WP-03 design may begin against provisional schemas, but adapter implementation must not invoke Feynman until WP-01 is accepted and WP-02 contracts are frozen. WP-04 is blocked until WP-01, WP-02 and WP-03 meet their exit criteria. WP-05 requires real artifacts from WP-04. WP-06 requires accepted WP-05 evidence.

| Work package | Initial state | Entry gate | Completion evidence |
|---|---|---|---|
| WP-01 Source Assurance | PARTIAL / INSTALL BLOCKED | Read-only source inventory | Assurance report, pin manifest, SBOM, vulnerability/license and reproduction evidence |
| WP-02 Architecture Mapping | PROPOSED | Architecture and candidate evidence | Accepted capability/interface specification and crosswalk |
| WP-03 HSO Adapter | NOT_STARTED | WP-01 accepted; WP-02 contracts frozen | Source SHA, tests, contract-validation receipts |
| WP-04 Host Activation | NOT_AUTHORIZED | WP-01/02/03 exit criteria and scoped GOV-01 approval | Named-host invocation, policy and read-back receipts |
| WP-05 Research Verification | NOT_STARTED | WP-04 real artifacts | Independent claim/source verification and negative tests |
| WP-06 ECDS/HSAR Integration | NOT_STARTED | WP-05 accepted evidence | Governed handoff and evidence-graph read-back |

## 7. Success metrics

North Star: **Time to Verified Capability**, not the number of installed tools, agents or generated papers.

Track at least:
- elapsed time from accepted request to independently verified claim/capability evidence;
- fraction of material claims with resolved source-to-claim links;
- citation resolution and claim-support accuracy;
- unsupported/fabricated claims caught by negative tests;
- reproducibility rate for claims labelled reproducible;
- source freshness and stale-evidence detection latency;
- successful invocation rate, cancellation success and unknown-outcome rate;
- cost per accepted research artifact and token/compute budget variance;
- percentage of research outputs resulting in a justified capability reuse/compose/integrate/extend/build decision.

Set targets only after a baseline test corpus exists. Do not fabricate benchmark scores before measurement.

## 8. Governance rules

- Candidate registration is not capability activation.
- Source pinning is not source assurance.
- Upstream CI pass is not independent HSO runtime verification.
- Feynman verifier output is not independent evaluator evidence.
- Adapter tests are not host invocation evidence.
- Host invocation is not ECDS acceptance.
- Research acceptance is not automatic capability promotion.
- Approvals are scoped to Action ID, target, exact source/adapter revisions, scope digest, evidence, expiry and nonce.
- Default decision is DENY. Unregistered actions, absent approvals, stale pins or changed scope fail closed.
- No merge to HSO main, HSMART change, deployment, secret provisioning, catalog promotion or autonomy increase is included in this proposal.

## 9. Initial blockers

1. Upstream npm audit code allowlists GHSA-3924-r96c-gp9w for minimatch 11.0.9, pinned through Pi 1.8.0. Require upstream remediation or a documented, bounded risk acceptance.
2. No independent HSO SBOM, full transitive license/notice analysis or independent vulnerability scan has been produced.
3. Three dependency lock entries carry install lifecycle scripts and require focused review.
4. Feynman telemetry is enabled by default; HSO must explicitly disable and verify it.
5. Upstream MCP configuration is a configurable Pi client surface, not an established HSO-callable Feynman server. HSO must implement and govern its own adapter boundary.
6. HSO policy explicitly says the generic plugin host bridge is not configured; only a narrow existing Skill Analyzer remote-MCP action is registered.
7. No HSO adapter repository was found. A child repository must be created separately under explicit repository-creation authorization and onboarded through HSO source assurance.
8. No Feynman runtime invocation from HSO has been performed.

## 10. Source references

- [Feynman upstream](https://github.com/Companion-Inc/feynman)
- [Pinned source commit](https://github.com/Companion-Inc/feynman/commit/334e3265291e200bff927f5408c9a44370b9b9ef)
- [Feynman v0.5.80 release](https://github.com/Companion-Inc/feynman/releases/tag/v0.5.80)
- [Feynman AGENTS.md](https://github.com/Companion-Inc/feynman/blob/main/AGENTS.md)
- [Feynman package manifest](https://github.com/Companion-Inc/feynman/blob/main/package.json)
- [Feynman package lock](https://github.com/Companion-Inc/feynman/blob/main/package-lock.json)
- [HSO Plugin Descriptor Standard](../../docs/PLUGIN-DESCRIPTOR-STANDARD.md)
- [HSO Source Repository Onboarding](../../docs/SOURCE-REPOSITORY-ONBOARDING.md)
- [HSO plugin package schema](../../contracts/plugin-package.schema.json)
- [HSO HSAR operating contract](../../docs/hsar/HSAR-REGISTRY-AND-OPERATING-CONTRACT.md)
- [HSO execution policy](../../governance/hso-execution-policy.json)
- [Initial Source Assurance Report](SOURCE-ASSURANCE-REPORT.md)
- [Pinned source manifest](source-pin-manifest.json)
