# Hypersystem Orchestrator

**A governed hybrid multi-repository ecosystem for independently developed AI plugins, skills, agents and specialized workflow systems.**

[![Catalog validation](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/workflows/catalog-validation.yml/badge.svg)](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/workflows/catalog-validation.yml)

## Mission

Hypersystem Orchestrator is the **central ecosystem repository** for a portfolio of independently maintained AI plugin projects.

Its operating rule is:

> **One plugin, one independent source repository. One ecosystem, one central architecture and governance repository.**

The parent repository owns the ecosystem catalog, architecture boundaries, cross-project contracts, dependency and compatibility policy, governance, distribution eligibility, platform adapter contracts and progressive roadmap. Each plugin's own repository remains the canonical source of its implementation, skills, manifests, references, tests and release history.

This is a hybrid multi-repository architecture. It is not a monorepo, does not silently absorb child source code, and does not make plugin capabilities executable merely by listing them.

## What is included now

The registry contains **30 plugin identities** supplied for this ecosystem.

Five verified official plugin source repositories are pinned as Git submodules:

| Plugin / source | Repository | Visibility | Pinned source |
|---|---|---|---|
| SKILL ANALYZER | [skill-analyzer](https://github.com/hsaidno-cpu/skill-analyzer) | Public | plugins/skill-analyzer |
| A.S.F.R.E.E (Canonical) | [A.S.F.R.E.E](https://github.com/hsaidno-cpu/A.S.F.R.E.E) | Public | plugins/asfree |
| Anatomi Prompt V3.0 — Octa-Prompt | [anatomi-prompt-strategis](https://github.com/hsaidno-cpu/anatomi-prompt-strategis) | Private | plugins/anatomi-prompt-strategis |
| Video Explainer Promkes | [VIDEO-ANIMATION-EXPLAINER-PROMKES-PROMPT-CREATOR](https://github.com/promkespkmbinuang-coder/VIDEO-ANIMATION-EXPLAINER-PROMKES-PROMPT-CREATOR) | Public | plugins/video-explainer-promkes (source 4.1.9; deployment 4.1.12) |
| Skill Developer Orchestrator | [SPDO](https://github.com/promkespkmbinuang-coder/SPDO) | Public | plugins/skill-developer-orchestrator (0.1.0) |

The other plugin identities remain recorded with explicit source states. Instruction snapshots and candidate repositories are not treated as canonical distributable source packages.

## The 30 registered plugins

1. Video Explainer Promkes V4.1.12
2. Skill Developer Orchestrator
3. Evaluator Team
4. Master Photo Restoration
5. Anatomi Prompt V3.0 — Octa-Prompt
6. SKILL ANALYZER
7. GODEX Motion Audio
8. AI Prompt Finder & Creator
9. Agent Jailbreak Skill DS
10. Motion Graphic by arifanara V.01
11. Plugin Agent Orchestrator
12. Photo Fixer
13. A.S.F.R.E.E (Canonical)
14. A.S.F.R.E.E Legacy (redirect-only)
15. Cortex Workbench
16. CommandCraft 56
17. Agent Skills Atlas
18. People & Business Competency Academy
19. AI Workflow Systems Orchestrator
20. GrowthForge Business OS
21. PVEE Promkes Super Orchestrator
22. Progressive Roadmap Evaluator (PRE)
23. Ponytail Engineering System
24. Executive Workday Orchestrator
25. Vibe Coding Mentor
26. HSAR — HSO System Anatomy & Architecture Registry
27. Multifunctional Fullstack Developer Orchestrator
28. External Security Research Orchestrator (ESRO)
29. S3DM — Smart 3D Modeling & Photorealistic Rendering Engine
30. Pemandu Pembuatan Motion Graphic Vertikal (9:16)

The machine-readable identities and statuses are in [catalog/plugins.json](catalog/plugins.json).

## External Security Research Orchestrator (ESRO)

ESRO is a private ChatGPT Plugin Creator package for authorized external bug bounty and third-party red-team engagements. The parent repository stores metadata only; private skill bodies are not copied here. It uses a mandatory written authorization/scope gate, non-destructive validation, evidence redaction, program-first severity triage and reproducible reporting. Internal Active Directory, persistence, evasion, malware, C2, phishing, credential attacks, DoS and out-of-scope third-party testing are excluded. See [ESRO integration and operating contract](docs/EXTERNAL-SECURITY-RESEARCH-ORCHESTRATOR.md) and the [metadata-only private source pointer](plugin-instructions/external-security-research-orchestrator/SOURCE-POINTER.md).

## Distribution and cross-platform installation

The ecosystem supports three selection modes at the contract level:

- **Single:** select exactly one plugin.
- **Multi:** select two or more explicit plugins.
- **Full Suite:** dynamically resolve every package currently eligible for the selected platform, not every catalog identity.

The distribution registry separates package readiness from source registration. It explicitly excludes snapshot-only packages, incomplete candidates, rights-uncleared packages and legacy redirects. A bundle is an installation envelope; it does not merge plugin source, ownership, permissions or versions.

The current change adds:
- [Distribution eligibility registry](catalog/distribution-registry.json)
- [Platform adapter registry](catalog/platform-registry.json)
- [Distribution architecture](docs/DISTRIBUTION-ARCHITECTURE.md)
- [Installation and runtime hierarchy](docs/INSTALLATION-AND-RUNTIME-HIERARCHY.md)
- [Cross-platform adapter matrix](docs/PLATFORM-ADAPTER-MATRIX.md)
- [Package and installation contracts](contracts/)

**Implementation status:** this is a versioned architecture, schema, static eligibility registry and dry-run resolver baseline. No general-purpose child-plugin production installer or remote MCP gateway is implemented. A narrow native Claude Code marketplace/skills adapter is provided separately; its host activation and runtime evidence remain NOT_RUN. At the initial baseline, zero child plugin portfolio packages are marked installable. The separate HSO Claude Code adapter is an ecosystem integration package and does not promote any child catalog record to installable. The resolver returns blockers rather than pretending that registered identities or instruction snapshots are ready for installation.

Run:

~~~bash
python tools/validate_distribution.py
python tools/resolve_distribution.py --manifest distribution/manifests/manifest.example.json
~~~

The resolver is plan-only. It does not download, install, enable, authorize or execute plugins. See [distribution/README.md](distribution/README.md) for the operational boundary.

## Claude Code marketplace

This repository exposes a native Claude Code marketplace at .claude-plugin/marketplace.json. It lists one HSO-authored integration package at integrations/claude-code/plugins/hso-ecosystem.

Install from a terminal:

~~~bash
claude plugin marketplace add hsaidno-cpu/Hypersystem-Orchestrator
claude plugin install hso-ecosystem@hso-ecosystem-marketplace
claude plugin list
~~~

The package currently provides two skills:

- /hso-ecosystem:ecosystem-audit — inspect a repository's architecture, source authority, governance and evidence state.
- /hso-ecosystem:plugin-adapter-design — design a host-specific plugin adapter without flattening HSO's multi-repository ownership model.

Validate the marketplace and plugin with the Claude Code CLI:

~~~bash
claude plugin validate .
claude plugin validate ./integrations/claude-code/plugins/hso-ecosystem
~~~

The repository CI runs an additional standard-library structural validator. That check is not a substitute for Claude Code's own validator or a real host installation/invocation test. The adapter contains skills only: it does not ship the 27 child-plugin packages, private instruction snapshots, an MCP server, or a live HSO runtime. Those child packages retain their separate source, license and distribution gates.

See [Claude Code Adapter](docs/CLAUDE-CODE-ADAPTER.md) for architecture, security boundaries and acceptance evidence.

## Ponytail Engineering System

[Ponytail integration and ownership contract](docs/PONYTAIL-ENGINEERING-INTEGRATION.md). The package is USER/PRIVATE; only its metadata pointer is kept here. The upstream Ponytail repository is cited as methodology provenance, not as the derivative package's canonical source.

## Engineering components

Platform-level infrastructure and integration components are tracked separately from the 30 ChatGPT plugin identities in [catalog/engineering-components.json](catalog/engineering-components.json). The registry records component ownership, source repository, exact source head, CI provenance, authority boundaries and host-acceptance state. A registry entry does not imply deployment or runtime readiness.

The initial HSO Obsidian Knowledge Bridge record is a **private implementation baseline** with a draft child PR. Exact-head CI has passed, but its runtime remains `NOT_CONNECTED` and all ten host acceptance criteria remain `PARTIAL` until a real Obsidian vault, Local REST API with MCP endpoint, credentials and live security tests are verified. It is an engineering component, not a plugin catalog identity or a Git submodule.

See [Engineering Component Registry](docs/ENGINEERING-COMPONENT-REGISTRY.md) and [its schema](contracts/engineering-component-catalog.schema.json).

## Repository map

- catalog/ — plugin identity, source inventory, compatibility, distribution eligibility and platform adapter registry.
- plugins/ — pinned Git submodules; source code remains in each independent repository.
- plugin-instructions/ — isolated instruction bundles or source pointers; snapshots do not become distributable source.
- distribution/ — dry-run installation manifests and package selection examples.
- contracts/ — registration, handoff, package, installation, entitlement and lock schemas.
- architecture/ — system boundary, responsibility matrix, positioning, routing, integration topology, ecosystem control-plane operating contract and dated HSMART UEDE consumer status.
- governance/ — contribution, authority, security, versioning, release and snapshot rules.
- roadmap/ — progressive stages, source-repository onboarding backlog and evidence-based exit criteria.
- tools/ — repository-local validators, dry-run resolver, plan compiler and supervised sandbox runtime.
- tests/ — catalog/distribution/eligibility regressions, C2/C3 contract assurance, planning and runtime recovery/security tests.
- .github/workflows/ — automated static validation.

## Plugin instruction registry

The parent maintains an isolated instruction boundary or metadata-only source pointer for registered plugins. The public instruction index contains 313 enumerated skill metadata records. The machine-readable `total_skill_records` count is 385, including private skill definitions represented by metadata-only pointers. ESRO contributes 13 private skill definitions; their instruction bodies and per-skill metadata are not mirrored into this public repository. Private Plugin Creator packages remain private; this repository stores only package pointers and available metadata, not private instruction bodies. Start at [plugin-instructions/README.md](plugin-instructions/README.md) and inspect [catalog/instruction-snapshots.json](catalog/instruction-snapshots.json).

## Distinct plugin positioning

The normative responsibility boundaries are in [PLUGIN-POSITIONING.md](architecture/PLUGIN-POSITIONING.md) and [ROUTING-AND-NON-DUPLICATION-OVERRIDES.md](architecture/ROUTING-AND-NON-DUPLICATION-OVERRIDES.md). Cross-plugin interfaces are tracked in [catalog/compatibility-matrix.json](catalog/compatibility-matrix.json), and progressive verification is in [COMPATIBILITY-AND-TEST-PLAN.md](docs/COMPATIBILITY-AND-TEST-PLAN.md).

- SKILL ANALYZER owns general analytical methodology; A.S.F.R.E.E owns forensic anatomy of AI plugins and controlled reconstruction.
- People & Business Competency Academy owns the development and evidence-based transfer of human People/Business Skills; Agent Skills Atlas owns AI capability inventory, while GrowthForge owns business-domain decisions and deliverables.
- Evaluator Team owns independent quality judgement; SDO owns the engineering lifecycle and accepted implementation.
- Anatomi Prompt audits/designs prompts using eight Octa-Prompt pillars; AI Prompt Finder & Creator analyzes source content and turns it into a prompt.
- Executive Workday Orchestrator owns workday-level task, project, meeting, communication, focus and review coordination; it delegates generic workflow architecture to WSO, agent-product lifecycle to Plugin Agent Orchestrator, source engineering to SDO, independent judgement to Evaluator Team and universal prompt architecture to Anatomi Prompt.
- Vibe Coding Mentor owns non-IT software-product discovery, PRD/MVP specification and PRD-to-AI-builder prompt compilation; its canonical source is private and HSO route selection remains blocked until a dedicated plugin host adapter is verified.
- Photo Fixer owns general photo editing; Master Photo Restoration is reserved for restoration of old/damaged photographs.
- GODEX owns audio/voice-over truth and post; Motion Graphic owns general visual-first animation; PVEE owns health communication truth/governance; Video Explainer owns the technical production engine after PVEE approval.
- Pemandu Motion Graphic Vertikal owns the beginner-facing seven-stage 9:16 workflow and preview-first handoff; it does not replace Motion Graphic's general art direction, GODEX's audio truth, or PVEE/Video Explainer's health-production boundaries.

## Version reconciliation

Plugin Creator package versions, canonical Git source versions and embedded skill-header versions remain distinct. Verified mismatches include Video Explainer deployment 4.1.12 versus source 4.1.9, SKILL ANALYZER source 1.3.0 versus package 1.0.0, and A.S.F.R.E.E source 0.5.0-rc.1 versus package 0.3.2. SDO's package version matches at 0.1.0 but instruction content drift remains unresolved. See [PACKAGE-VERSION-MATRIX.md](docs/PACKAGE-VERSION-MATRIX.md) and [VERSION-RECONCILIATION.md](docs/VERSION-RECONCILIATION.md).

## Source inventory

Five official source repositories are pinned, two candidate/incomplete source repositories are tracked, 20 plugin identities remain pending an accepted canonical Git source, two private source repositories are separately verified, and one identity is a legacy redirect. The new Fullstack Developer Orchestrator remains pending its own canonical repository; HSO stores a private-package pointer only. See [SOURCE-REPOSITORY-STATUS.md](docs/SOURCE-REPOSITORY-STATUS.md). An instruction snapshot is not a canonical source repository.

## Skill migration audit

The date-bound, evidence-backed migration baseline is documented in [SKILL-MIGRATION-FORENSIC-BASELINE-2026-11-23.md](docs/SKILL-MIGRATION-FORENSIC-BASELINE-2026-11-23.md). It separates catalog coverage, canonical source onboarding, source-content parity, compatibility testing and distribution readiness. An indexed instruction is not proof of canonical source synchronization.

The ecosystem-level operating model, route arbitration, authority boundaries and execution gates are specified in [SUPER-ORCHESTRATOR-CONTROL-PLANE.md](architecture/SUPER-ORCHESTRATOR-CONTROL-PLANE.md). This is a design/control-plane contract, not a claim that a hosted runtime or automatic plugin dispatcher is deployed. The portable eight-pillar operating instruction is [HSO-SUPER-ORCHESTRATOR-MASTER-PROMPT.md](prompts/HSO-SUPER-ORCHESTRATOR-MASTER-PROMPT.md); it remains a draft until target-host testing and owner release.

A plan-only [Autonomous Specialist Coordination (ASC)](docs/ASC-ARCHITECTURE-AND-OPERATING-CONTRACT.md) service now resolves one primary owner and bounded specialists from the existing route registry, computes dependency waves, evaluates capability/policy blockers, and emits scope-bound handoff plans. ASC v0.1 does not invoke specialists or dispatch runtime actions; generic plugin host invocation remains blocked unless an exact adapter and host-native evidence are registered.

ASC-G0 is followed by a separate [ASC-G1 Registry Reconciliation & Discovery](docs/ASC-G1-REGISTRY-RECONCILIATION.md) implementation on a stacked feature branch. G1 snapshots the 83-row HSAR component projection, builds an explicit 28-identity crosswalk, checks repository/source and version lineage, reconciles descriptor/runtime capability references, and emits a digest-bound read-only report. Its current disposition is RECONCILED_WITH_BLOCKERS / NOT_ACCEPTED; it does not enable host activation, specialist invocation, repository mutation or Notion writes.

A bounded [plan-only workflow planner](docs/HSO-PLAN-ONLY-ORCHESTRATOR.md) now validates declared owners, capability states, authority, approvals and DAG dependencies. It returns an ordered plan and blockers; it does not invoke plugins or dispatch work.

A controlled [Super-Orchestrator runtime](docs/HSO-SUPER-ORCHESTRATOR-RUNTIME.md) probes registered capabilities, arbitrates one primary owner plus bounded specialists, enforces policy, executes dependency-ordered work, verifies actual targets and records a hash-chained audit. The always-on CI path proves the sandbox runtime only. A separate P0 Remote MCP adapter for one SKILL ANALYZER tool is registered on the PR branch, but its public endpoint/OIDC configuration is not yet verified; no live plugin invocation is claimed. Generic plugin dispatch, generic multi-server MCP and staging/production remain blocked.

The next step is a deliberately narrow [P0 Codex CLI host invocation pilot](docs/HSO-P0-CODEX-SKILL-INVOCATION-PILOT.md): one pinned SKILL ANALYZER source, one Codex CLI host, one approval-gated synthetic task and one invocation receipt. Its live paid call is manual-only and remains NOT_RUN until the protected default-branch workflow is explicitly approved; it does not enable generic plugin dispatch.

## Architecture principles

1. **Single source of truth:** plugin implementation stays in its own repository; the parent records exact source URL, branch, version and pinned commit.
2. **One owner per concern:** each plugin retains a bounded responsibility; overlapping capabilities are resolved by explicit primary ownership and handoff contracts.
3. **No false execution claims:** discovery, inventory, mapping, submodule pinning, installation, host activation, runtime invocation and production deployment are different lifecycle states.
4. **No dependency cycles:** integrations are directed, contract-based and reviewed before acceptance.
5. **Least privilege:** source repository access, credentials, connector permission and consequential actions remain scoped and explicit.
6. **Reproducibility:** source integrations are pinned to immutable commit SHAs; updates are reviewed changes.
7. **Independent releases:** child plugin versions are independent from the parent ecosystem version.
8. **Preserve provenance and license:** child licenses and terms continue to apply; the parent license does not relicense them.

## Validate

Requires Python 3.10+. Catalog and distribution validation and the plan-only planner use the Python standard library. Contract/regression tests also use the pinned test dependencies in `requirements-test.txt`.

~~~bash
python -m pip install -r requirements-test.txt
python tools/validate_catalog.py
python tools/validate_distribution.py
python tools/plan_hso_workflow.py examples/hso-workflow-plan.example.json
python tools/hso_super_orchestrator.py discover --output /tmp/hso-capabilities.json
python tools/hso_super_orchestrator.py run examples/hso-runtime-execution.example.json --workspace /tmp/hso-target --ledger /tmp/hso-ledger.sqlite --audit /tmp/hso-audit.jsonl --receipt /tmp/hso-receipt.json
python tools/hso_super_orchestrator.py verify-audit /tmp/hso-audit.jsonl
python -m unittest discover -s tests -v
~~~

The example intentionally reports blockers for capability states marked `NOT_CHECKED`; the planner exits successfully only because the declared plan is structurally valid. A blocker is not silently promoted to readiness. Static CI checks and plan generation do not prove that ChatGPT, Claude, Gemini or Copilot can install or run a plugin. Host activation and real runtime invocation require separate evidence for each target.

## Notion project documentation

Read [docs/NOTION-DOCUMENTATION.md](docs/NOTION-DOCUMENTATION.md) for the Notion knowledge hub. GitHub remains authoritative for versioned engineering artifacts, schemas, tests, governance files and release history; Notion explains the architecture, decisions and operating procedures.

## Related but separate platform

[HSMART](https://github.com/hsaidno-cpu/HSMART) is tracked as a related platform repository, not merged into this plugin portfolio. Any future integration requires an explicit interface contract and approved architecture decision record.

The current consumer integration snapshot is documented in [HSMART-UEDE-CONSUMER-STATUS-2026-11-25.md](docs/architecture/HSMART-UEDE-CONSUMER-STATUS-2026-11-25.md). It records the HSMART PR #32–#36 stack, the pinned 23-plugin/265-skill catalog, Mission Control source-connection state and the non-claims around live invocation and roadmap acceptance.

## License and source rights

The parent repository's license governs only material authored in this repository. It does not relicense submodules, plugins or third-party assets. Each child repository's own license and usage terms continue to apply.


## PRE–RPEDS shared roadmap DNA federation

PRE Standalone and RPEDS are two first-class manifestations of one jointly evolved roadmap competency. PRE remains independently usable. RPEDS remains the native A.S.F.R.E.E roadmap workstream with its four original modules. They share R0–R9 semantics, roadmap objects, evidence, progress, gate, adaptive decision, audit, closure, learning and release contracts while keeping host-specific extensions. AFSA adapts shared capabilities to each host's SOP, authority, security, privacy and data boundaries without deleting host behavior.

The HSO federation registry is catalog/pre-rpeds-federation.json. Its runtime source and operating contract are documented in docs/PRE-RPEDS-FEDERATION-AND-AUTO-SYNC.md. The Supabase registry and pre-core-federation Edge Function are deployed, but end-to-end release event delivery remains unaccepted. Plugin Creator USER/PRIVATE releases still need an authenticated publisher or scheduled polling bridge; no canonical PRE source repository or event publisher is registered. Auto-adoption remains disabled until host adapters, scoped credentials, CI, rollback and read-back are verified.


## Proposed REA Defense Superhead

A defensive TypeScript package proposal for artifact exposure audits, integrity baselines, inert canary observability, bounded MCP access, and release verification is documented in [proposals/rea-defense-orchestrator/README.md](proposals/rea-defense-orchestrator/README.md). Its descriptor is [orchestrator.manifest.json](proposals/rea-defense-orchestrator/orchestrator.manifest.json), with the required source/identity/CI/GOV-01 gates in [registration-checklist.md](proposals/rea-defense-orchestrator/registration-checklist.md).

**Status: PROPOSED_REGISTRATION only.** It is not added to `catalog/plugins.json` until a canonical child repository, immutable source commit, genuine platform identity/release evidence, source-package parity, and GOV-01 approval are available.

## Proposed Interactive Engineering Workspace Orchestrator (IEWO)

A private specialist workspace package for architecture documents, editable diagram/component models, workflow/state-machine design, bounded code verification, and source-linked engineering history.

- Package: Plugin Creator `USER / PRIVATE`, version `0.1.0`; Plugin Creator ID: `plugins_6b24d1d46888819187a9b80018af08db`.
- Release: `splugrel_6b24d1d70be48191932c6c2f2c41cb0c`.
- Parent integration contract: [IEWO architecture and HSO integration](docs/INTERACTIVE-ENGINEERING-WORKSPACE-ORCHESTRATOR.md).
- Private package pointer: [IEWO package reference](plugin-instructions/interactive-engineering-workspace-orchestrator/PRIVATE-PACKAGE-REFERENCE.md).
- Notion architecture record: [Interactive Engineering Workspace Orchestrator — Architecture & HSO Integration Contract v0.1.0](https://app.notion.com/p/43a99868397f81cd8826c900af5f8295).

**Disposition: PROPOSED_SPECIALIST / NOT_REGISTERED_IN_CANONICAL_CATALOG / HOST_NOT_VERIFIED / NOT_ACTIVE.** The current 28-entry plugin catalog, descriptor baseline and ASC-G1 crosswalk are not changed by this documentation-only proposal. No HSO dispatch route or runtime capability is implied. Registration requires source/identity reconciliation, contract and CI updates, host adapter qualification, independent verification and the applicable GOV-01 approval.

IEWO consumes HSO/HACP governance and HSAR identity, and reuses the existing Mission Control Architecture Workspace. It must not introduce a second Action Ledger, approval engine, event inbox/outbox, capability registry or ecosystem lifecycle controller.

## HSO Autonomous Control Plane (HACP)

HACP is the HSO-owned logical control plane that extends the existing CP-01..CP-09 contract. It does not replace the HSO runtime or create a second source of truth. The architecture is proposed and not implemented.

- [HACP architecture](architecture/HACP-ARCHITECTURE.md)
- [HACP 16-subsystem registry](catalog/hacp-subsystem-registry.yaml)
- [HACP autonomy gates G0-G5](governance/hacp-autonomy-gates.yaml)
- [HACP implementation roadmap](docs/HACP-IMPLEMENTATION-ROADMAP.md)
- [HACP P0 reconciliation and contract freeze](docs/HACP-P0-RECONCILIATION-AND-CONTRACT-FREEZE.md)
- [HACP ↔ HSAR-SOM integration contract](architecture/HACP-HSAR-SOM-INTEGRATION.md) and [schema](contracts/hso-hsar-som-integration.schema.json)

Kestra OSS is the proposed replaceable workflow execution backend, not policy or approval authority. HSO PostgreSQL 16 is the canonical HACP Action Ledger and governance-state store; Kestra's own database is limited to execution metadata. The existing Next.js Mission Control is targeted for self-hosted Docker deployment behind Caddy and the HSO FastAPI API, with no Vercel dependency. GOV-01 remains the human approval authority. See the architecture, registry, autonomy-gates and roadmap documents for the complete contract. The self-hosted topology is proposed and is not a deployment claim.


## Agent Team Master Orchestrator — proposal

A private Plugin Creator package has been created for project-level, evidence-driven agent-team architecture. It is subordinate to HSO/HACP and does not create a second master control plane, Action Ledger, approval authority, or live dispatch service.

- [Architecture and integration proposal](docs/AGENT-TEAM-MASTER-ORCHESTRATOR.md)
- [Registration proposal and boundaries](proposals/agent-team-master-orchestrator/README.md)
- [Metadata-only private package pointer](proposals/agent-team-master-orchestrator/orchestrator.manifest.json)
- [Registration checklist](proposals/agent-team-master-orchestrator/registration-checklist.md)
- [Notion architecture record](https://app.notion.com/p/43699868397f8175afceccaffeca9adc)

**Status:** PROPOSED_REGISTRATION / NOT_REGISTERED / NOT_LIVE_INTEGRATED. The USER/PRIVATE plugin instruction body is not mirrored into this repository. Host adapter, invocation, independent verification and deployment require separate evidence and approvals.
