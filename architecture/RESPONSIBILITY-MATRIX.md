# Responsibility and Routing Matrix

This matrix is normative for ecosystem-level routing. The detailed product philosophies, non-ownership boundaries and handoff rules are in [PLUGIN-POSITIONING.md](PLUGIN-POSITIONING.md).

## 0. Ecosystem-level control-plane boundary (outside the plugin catalog)

**Hypersystem Orchestrator (HSO) is the parent ecosystem control plane, not an additional plugin identity or a domain-specialist substitute.** It coordinates the use of the registered plugin portfolio; it does not duplicate their internal expertise or claim that a runtime dispatcher is deployed.

HSO owns the cross-ecosystem control concerns:

- request intake, scope and authority classification;
- catalog/source/version/provenance lookup;
- selection of exactly one primary plugin owner for each work package;
- dependency ordering and construction of explicit handoff plans;
- enforcement of shared contract, evidence, status and stop semantics;
- aggregation of results, test evidence, unresolved risks and roadmap handoffs;
- parent-repository governance, source pins, compatibility and distribution eligibility records.

HSO does **not** own the specialist decisions below: general analytical method selection (SKILL ANALYZER), plugin technical forensics (A.S.F.R.E.E), independent quality judgement (Evaluator Team), skill/plugin source engineering (SDO), reusable workflow design (AI Workflow Systems Orchestrator), non-IT product discovery and PRD authoring (Vibe Coding Mentor), roadmap progression/adaptation (PRE), or agent runtime implementation/operation (Plugin Agent Orchestrator). It does not override domain truth owners such as PVEE.

Routing invariant: HSO may coordinate several work packages, but every package has one primary decision owner. Supporting specialists are added only when they produce a distinct required artifact or control. A registry record, instruction snapshot, or declared handoff is not proof that a host can invoke the named plugin.

For the intended operating sequence and maturity gates, see [SUPER-ORCHESTRATOR-CONTROL-PLANE.md](SUPER-ORCHESTRATOR-CONTROL-PLANE.md).


## 0.1 HACP Hyperloop and single-authority responsibility

**HACP is the governed evolution of HSO's existing CP-01–CP-09 control plane. Hyperloop Autopilot is an operating mode of HACP, not a new orchestrator, plugin identity or competing control plane.**

HACP owns one canonical Action lifecycle: observe and reconcile approved sources, diagnose bounded gaps, arbitrate the route, compile the Plan/DAG, apply policy, dispatch approved work through replaceable execution engines, verify independently, maintain checkpoints, and close only after evidence and audit acceptance. Its persistent operational state is intended for the HSO PostgreSQL Action Ledger after the data-authority decision and physical host are accepted. The current design is not an operational deployment claim.

| Domain / component | Owns | Must not own |
|---|---|---|
| HSMART | System foundation and cross-system architecture | HSO Action state, HSO operational approval or a second HSO control plane |
| HSO / HACP | Ecosystem intake, source reconciliation, canonical Action and Plan, final route acceptance, policy enforcement, execution dispatch, lifecycle state, checkpoints, evidence aggregation, verification and closure | Specialist domain analysis or human approval |
| PRE / RPEDS | Roadmap structure and lifecycle, milestones, progress semantics, roadmap acceptance and learning | Repository execution, worker dispatch or HSO Action authority |
| HSAR Core | System/component anatomy, identity, source provenance, capability inventory, evidence and gap analysis | HSO policy, Action state, execution authority or GOV-01 approval |
| HSAR-SOM | Evidence-bound situational selection of a proposed primary leader, co-leads/supporting specialists, capability coverage and missing capabilities | Final route acceptance, Plan/DAG mutation, Action state, policy decision, permission, credential, execution, approval, VERIFIED or closure |
| AI Workflow Systems Orchestrator (WSO) | Reusable workflow/SOP architecture and process composition | HACP runtime dispatch, canonical Action state or policy enforcement |
| Execution Engine / worker adapters | Execute the exact bounded, authorized HSO envelope and return execution receipts | Route/policy/approval authority, canonical state, evidence acceptance or final verification |
| Evaluator Team | Independent quality judgement and acceptance recommendation | Implementation ownership or permission to execute |
| GOV-01 | Sole human approval authority for policy-defined consequential actions and autonomy-boundary changes | Routine technical execution or automatic delegation of approval to SOM |

**Decision sequence:** HSAR diagnoses and supplies evidence; SOM recommends leadership; HSO validates the receipt and independently accepts/rejects the route; HSO compiles the Plan/DAG and applies policy; GOV-01 approves only when required; an execution engine performs bounded work; HSO CP-07 independently verifies. No earlier decision can impersonate a later authority.

The SOM interface is specified in [HACP ↔ HSAR-SOM Integration Contract](HACP-HSAR-SOM-INTEGRATION.md). The current interface uses the existing [HSAR-SOM decision-receipt schema](../contracts/hsar-som.schema.json); it does not create a second capability graph or duplicate the SOM ledger.

## 0.2 CHSCAO — HSAR Capability Activation Superhead (proposed)

| Role | Owns | Does not own |
|---|---|---|
| CHSCAO | Contextual intent interpretation; capability-profile discovery; affinity and negative-trigger analysis; eligibility diagnostics; overlap suppression; minimum sufficient specialist candidate set; typed activation proposal | Evidence-qualified leadership; HSAR case lifecycle; global route acceptance; Action/Plan mutation; dispatch; permission; approval; VERIFIED/CLOSED |

**Decision sequence:** CHSCAO proposes relevant candidates with provenance and explicit uncertainty; HSAR-SOM independently qualifies and proposes leadership/collaborators under its source/performance policy; HSO/HACP validates the receipt, accepts or rejects the route, compiles the canonical Plan/DAG and retains Action/dispatch authority; `hsar-orchestrator` owns the accepted HSAR case workflow; GOV-01 approves reserved actions. CHSCAO is not a seventh forensic spearhead or a second case/global orchestrator.


## 1. Primary route by dominant intent

| Dominant user intent | Primary plugin | Supporting plugin when needed | Do not route to |
|---|---|---|---|
| General analytical methodology for a business, policy, organization, social, strategic, technical or decision problem | SKILL ANALYZER | Evaluator Team, GrowthForge, A.S.F.R.E.E for a plugin anatomy case | A.S.F.R.E.E solely because the word “system” appears |
| Natural-language task requiring implicit discovery/composition of HSAR or ecosystem specialists | CHSCAO (candidate activation proposal) | HSAR-SOM for evidence-qualified leadership; HSO/HACP for final route and dispatch; the primary/domain specialist for the owned deliverable | Treating CHSCAO affinity as permission, invocation evidence or a replacement for the responsible specialist |
| Forensic anatomy and reconstruction of an AI plugin/skill/agent | A.S.F.R.E.E Canonical | SKILL ANALYZER for methods; Agent Jailbreak DS for security; SDO for engineering lifecycle | A.S.F.R.E.E Legacy |
| Independent skill/plugin evaluation, scoring, ranking or redesign | Evaluator Team | SKILL ANALYZER for analytical methods; Anatomi Prompt for eight-pillar structure | SDO as independent judge of its own implementation |
| Build, modify, reconstruct, test or release an AI skill/plugin | Skill Developer Orchestrator | A.S.F.R.E.E, Evaluator Team, Anatomi Prompt | Multiple simultaneous write owners |
| Design the minimum complete software change, audit a codebase, review a diff, or produce a risk-based engineering dossier | Ponytail Engineering System | SDO for source engineering; Evaluator Team for independent acceptance; A.S.F.R.E.E only when the target is plugin/system anatomy | Generic analysis, source writes/releases without SDO, or treating a skill as an execution runtime |
| Audit or construct a prompt using eight Octa-Prompt pillars | Anatomi Prompt V3 — Octa-Prompt | AI Prompt Finder before it when a prompt must first be reconstructed from content | Prompt Finder as a substitute for eight-pillar structural audit |
| Analyze image/video/document/design/content and turn it into a prompt | AI Prompt Finder & Creator | Anatomi Prompt for optional eight-pillar hardening | Anatomi Prompt alone when the source content itself must be analyzed |
| Turn a non-IT digital-product idea into a structured PRD, define MVP/requirements, or compile an accepted PRD into a builder prompt | Vibe Coding Mentor | GrowthForge for a distinct business opportunity brief; Anatomi Prompt for universal prompt architecture; AI Prompt Finder only for source-content/reference reconstruction | Generic prompt generation, reusable workflow architecture, or actual application execution/deployment |
| General photo edit, retouch, object/background, product photo or visual enhancement | Photo Fixer | Master Photo Restoration only when restoration is the actual task | Master Photo Restoration for ordinary editing |
| Restore an old/damaged/faded/blurred/archival photo | Master Photo Restoration | Photo Fixer only for separate general-editing work requested in addition | Photo Fixer as the primary restoration specialist |
| Audio/VO analysis, transcript provenance, timing, caption timing, sound and mix | GODEX Motion Audio | Motion Graphic or Video Explainer for visual/renderer work | Motion Graphic as owner of audio provenance |
| General visual-first motion graphics/explainer production | Motion Graphic by arifanara | GODEX for audio/VO; Prompt Finder for references | PVEE unless the work is health communication |
| Health-promotion campaign, claim verification, Fact Lock, safe wording or audience impact | PVEE Promkes Super Orchestrator | Video Explainer, GODEX, Motion Graphic | Generic motion/audio plugin as health-truth authority |
| Renderer-neutral technical production of an approved health explainer | Video Explainer Promkes | PVEE for approved health package; GODEX for audio; Motion Graphic for visual language where needed | PVEE as the renderer/production-code executor |
| Defensive jailbreak, prompt-injection, context-poisoning and agent tool-security work | Agent Jailbreak Skill DS | A.S.F.R.E.E for broader technical forensics; Plugin Agent Orchestrator for agent context | Offensive unauthorized target testing |
| Design, build, deploy, operate or scale an AI agent | Plugin Agent Orchestrator | Agent Jailbreak DS, Workflow Systems, GrowthForge | SDO unless the target object is a plugin/skill package |
| Design reusable workflows, SOPs, modular skill systems and project orchestration | AI Workflow Systems Orchestrator | Cortex Workbench, Plugin Agent Orchestrator | Plugin Agent Orchestrator unless an agent product is actually required |
| General learning, research, writing, thinking, productivity or coding | Cortex Workbench | SKILL ANALYZER, CommandCraft 56 | GrowthForge unless the main goal is business |
| Use a compact named command mode from the 56-command catalog | CommandCraft 56 | Cortex or GrowthForge as domain support | Assuming text aliases create native UI commands or runtime tools |
| Discover, inventory, map, classify or stage adoption of a skill/capability library | Agent Skills Atlas | SKILL ANALYZER, Workflow Systems | Treating a discovered/mapped skill as executable |
| Develop or evaluate a person's/team's observable People Skills or Business Skills, including learning practice and transfer | People & Business Competency Academy | GrowthForge for a distinct business deliverable; Agent Skills Atlas only for an AI-capability inventory | Routing individual competency development to GrowthForge or treating reading completion as mastery |
| Business model, market/customer, product, brand, finance, marketing, sales or operations | GrowthForge Business OS | Cortex, CommandCraft | General knowledge-work routing when business is dominant |
| Access the retired A.S.F.R.E.E identity | A.S.F.R.E.E Canonical via Legacy redirect | None | Legacy execution or Legacy fallback |

## 2. Hard ownership boundaries

| Decision / artifact | Single owner | Handoff contract |
|---|---|---|
| General analytical method selection | SKILL ANALYZER | Method Blueprint with question, assumptions, evidence needs and method limits |
| Plugin/package anatomy and forensic reconstruction case | A.S.F.R.E.E | Evidence dossier, component map, dependency/permission map and change assurance |
| Independent evaluation score and acceptance recommendation | Evaluator Team | Scoring rubric, findings, evidence, severity, recommendation and acceptance criteria |
| Minimal-complete software change method, read-only repository audit/review and engineering risk/test dossier | Ponytail Engineering System | Engineering Change Dossier to SDO; no repository write authority |
| Integrated skill/plugin engineering lifecycle | SDO | Requirement trace, change manifest, tests, read-back, PR and release evidence |
| Eight-pillar prompt architecture | Anatomi Prompt | Octa-Prompt master prompt and structural validation |
| Source-content analysis and reconstructed prompt | AI Prompt Finder & Creator | Observation/inference/unknown map and target-generator prompt package |
| Product discovery, requirements, MVP, PRD and PRD-to-builder prompt compilation for non-IT owners | Vibe Coding Mentor | Requirement-traceable PRD, product flows, acceptance criteria and staged builder prompts; no application execution |
| General photo-edit operation | Photo Fixer | Scoped edit plan and QA result |
| Archival/photo restoration operation | Master Photo Restoration | Restoration plan, identity-preservation constraints and reconstruction uncertainty |
| Audio/transcript/VO provenance and audio-post specification | GODEX | Audio dossier, timing classes, caption/audio plan and mix handoff |
| Generic visual design and motion package | Motion Graphic | Visual bible, storyboard, motion/timeline and render handoff |
| Health truth, claims, Fact Lock and campaign governance | PVEE | Approved Fact-Locked Production Brief |
| Promkes media production compiler and renderer-ready package | Video Explainer | Production manifest, media/render QA and technical handoff |
| Defensive AI-agent threat assessment | Agent Jailbreak DS | Threat model, safe test plan, finding register and layered mitigations |
| AI-agent product/runtime lifecycle | Plugin Agent Orchestrator | Agent Definition Package, deployment/operations and ecosystem state |
| Reusable workflow/process architecture | Workflow Systems Orchestrator | Workflow graph, SOP, role/contract/dependency map |
| Broad knowledge-work command routing | Cortex Workbench | Task contract and integrated knowledge-work deliverable |
| 56 text command alias semantics | CommandCraft 56 | Command profile and resolution |
| Capability inventory and adoption maturity | Agent Skills Atlas | Registry record, provenance and lifecycle state |
| Human competency development and learning-to-work transfer | People & Business Competency Academy | Baseline, deliberate practice, simulation, workplace evidence and milestone assessment |
| Business-domain decision/deliverable | GrowthForge Business OS | Business analysis, plan, model, experiment and operating deliverable |
| Legacy A.S.F.R.E.E compatibility | A.S.F.R.E.E Legacy | Canonical migration pointer only |

## 3. Adjacent-domain arbitration

### SKILL ANALYZER vs A.S.F.R.E.E

- Analyzer owns general analytical methodology and how to analyze an issue.
- A.S.F.R.E.E owns technical anatomy of plugins/skills/agents and supervised engineering.
- Analyzer can be a supporting method provider in an A.S.F.R.E.E case, but not a second case orchestrator.

### Evaluator Team vs SDO

- Evaluator Team assesses, scores, judges, challenges and recommends.
- SDO converts accepted requirements into controlled engineering changes, regression, integration and release preparation.
- Evaluator Team may prepare a narrowly scoped patch only when delegated; SDO remains lifecycle owner. One target repository/branch/path has one write owner at a time.

### Anatomi Prompt vs AI Prompt Finder

- Anatomi inspects the prompt as an instruction object and enforces eight pillars.
- Finder inspects source content/reference and turns it into a reconstructed/new prompt.
- Finder → Anatomi is a valid sequence when both content reconstruction and structural hardening are required.

### Photo Fixer vs Master Photo Restoration

- Photo Fixer is the default for ordinary editing.
- Master Photo Restoration is invoked only where deterioration/restoration is the actual purpose.
- Do not route ordinary retouch or background editing to Master Photo Restoration merely because it can improve a portrait.

### GODEX vs Motion Graphic vs PVEE vs Video Explainer

- GODEX owns audio and voice-over truth, timing and audio post.
- Motion Graphic owns general visual-first animation and visual production.
- PVEE owns health information truth, Fact Lock, campaign safety and audience evaluation.
- Video Explainer owns the Promkes production compiler after PVEE approval.
- These systems exchange artifacts; none inherits another's final decision.

## 4. Single-primary and supporting-route policy

1. Pick exactly one primary orchestrator for a task's dominant outcome.
2. Add a supporting plugin only if it owns a distinct output, control or required dependency.
3. Identify who owns the final decision before dispatch.
4. Handoffs must include source/version, input provenance, scope, constraints, capability status, expected output and acceptance criteria.
5. No plugin may override another plugin's domain truth registry or human approval authority.
6. Never infer an actual separate-agent invocation or runtime action from an instruction snapshot.

## 5. Unresolved source-alignment work

The positions above are the central ecosystem's accepted responsibility baseline. Some installed plugin instruction bundles still contain broad orchestrator scopes that overlap adjacent systems. Until their canonical source repositories are identified and their source instructions are reconciled, record those as POSITIONING_ACCEPTED_SOURCE_ALIGNMENT_PENDING. Do not claim each child plugin has already been rewritten.

## Ponytail vs SDO vs Evaluator Team vs A.S.F.R.E.E

- **Ponytail Engineering System** owns the engineering method: understand affected code, map blast radius, choose the smallest complete solution, perform read-only audit/review, define risk-based tests and track intentional shortcut debt.
- **Skill Developer Orchestrator (SDO)** owns accepted source engineering: edits, target-environment tests, repository writes, commits, pull requests, release preparation and source read-back. Ponytail's dossier is an input to SDO, not permission to mutate a repository.
- **Evaluator Team** owns independent quality judgement and acceptance recommendation. It must not be replaced by Ponytail's self-assessment or SDO's implementation report.
- **A.S.F.R.E.E** handles forensic anatomy and supervised reconstruction when the target is an AI plugin, skill, agent or system. It is not the default owner for ordinary software coding tasks.
- **HSO** remains the ecosystem control plane. It selects the registered specialist for a work package and validates declared handoffs; it does not execute the specialist or imply runtime dispatch.


## 4. Data Intelligence & Analytics — HSAR domain route

| Dominant intent | Primary owner | Conditional support | Authority boundary |
|---|---|---|---|
| Dataset profiling, KPI/metric definition, EDA, statistics, experiment, forecasting, BI and reproducible analytical evidence | HSAR — `hsar-data-analytics-orchestrator` | SKILL ANALYZER for general method selection; Agent Skills Atlas Data Analytics for reference/method discovery; GrowthForge Data Decision Intelligence for business BI context; Evaluator Team for independent acceptance | HSAR owns dataset analysis and statistical interpretation. HSO owns ecosystem route arbitration and handoff. |

**Non-duplication rules**
- SKILL ANALYZER remains the owner of general analysis methodology; it is not the dataset pipeline owner.
- A.S.F.R.E.E remains the owner of technical forensics of plugin/system artifacts, source, scripts, code, dependencies and permissions.
- Agent Skills Atlas Data Analytics is a foundational capability/method reference, not a live SQL connector or runtime service.
- GrowthForge Data Decision Intelligence contributes business interpretation and decision context, but does not silently redefine the canonical metric dictionary or source lineage.
- Plugin Agent Orchestrator and Agent Jailbreak Skill DS are conditional respectively for an actual agent lifecycle deliverable and defensive agent/data-access security work.
- CSO/Cortex remain supporting cognitive/research capabilities, not data-calculation authorities.
- Each HSO work package has one primary decision owner. Conditional reviewers require a separate artifact/control and distinct handoff evidence.

## 5. Roster reconciliation — preserve both six-member lists

| Roster | Six members | Governance purpose |
|---|---|---|
| HSO core domain owners | SKILL ANALYZER; A.S.F.R.E.E; Evaluator Team; Skill Developer Orchestrator; AI Workflow Systems Orchestrator; PRE/RPEDS | Ecosystem-level domain ownership and roadmap/source/evaluation/workflow governance. |
| HSAR primary forensic spearheads | SKILL ANALYZER; Anatomi Prompt v3.0 / Octa-Prompt; A.S.F.R.E.E; AI Workflow Systems Orchestrator; Evaluator Team; Skill Developer Orchestrator | HSAR's primary forensic and implementation-analysis roles. |

PRE/RPEDS remains an HSO core owner and conditional HSAR specialist, not a seventh HSAR spearhead. Anatomi Prompt v3.0 remains an HSAR primary spearhead and is not thereby promoted to HSO core owner. The new Data Analytics orchestrator is a distinct HSAR domain route, not a seventh spearhead or seventh HSO core owner.

The full delivery plan and capability gates live in `architecture/HSAR-DATA-ANALYTICS-INTEGRATION.md`.

## CREO — specialist reconciliation and evolution

| Concern | Primary owner | Conditional contributors | Non-ownership boundary |
|---|---|---|---|
| Cross-source requirement/PRD/decision crosswalk, duplicate/contradiction/gap disposition, provenance and drift report | CREO | HSAR for source forensics/evidence; product owner for material decisions | HSO retains global Action; source owners retain source authority |
| Component/capability anatomy and dependency lineage | HSAR | CREO for reconciliation/impact synthesis | CREO does not replace HSAR canonical registry |
| Software/system design, code/API/schema implementation and SWE/SYS verification | BIM-SALABIM SYSDEV | CREO for requirement/contract reconciliation; HSAR for independent evidence | CREO does not become engineering write owner |
| Global plan, dispatch, authorization, Action history and closure | HSO/HACP | CREO/HSAR/SYSDEV return specialist artifacts | No second master orchestrator or Action Ledger |
| Nine-dimensional assurance | HSAR 9E contract applied by CREO to reconciliation cases | Independent evaluator for separate acceptance | CREO cannot redefine 9E or self-accept critical results |

**Current maturity:** CREO is a private skills-only Plugin Creator package with a proposed HSO catalog/pointer integration. HSO descriptor, runtime adapter, indexing, invocation and operational acceptance remain NOT_VERIFIED / NOT_RUN.


## CHSCAO — contextual activation boundary

CHSCAO is the proposed HSAR Capability Activation Superhead. It identifies likely specialist needs from task context and produces a reasoned candidate/handoff proposal. HSAR-SOM retains evidence-bound leadership selection, `hsar-orchestrator` retains HSAR case flow, and HSO/HACP retains final route acceptance, Action Ledger, policy, dispatch and closure. The CHSCAO USER/PRIVATE package is declarative/skills-first; its host callability is NOT_VERIFIED.
