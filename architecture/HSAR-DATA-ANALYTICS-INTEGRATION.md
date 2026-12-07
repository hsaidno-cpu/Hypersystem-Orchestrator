# HSAR Data Intelligence & Analytics — HSO Integration Contract

**Date:** 2026-11-28  
**HSAR package:** 0.6.1 (Plugin Creator USER/PRIVATE)  
**Plugin ID:** `plugins_6b07184f648081918f51a8495b59deac`  
**Current release:** `pluginrel_6b0ad826766c8191aba0f770cade7f68`  
**HSO repository baseline:** `bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2`  
**Integration state:** `DECLARATIVE_ROUTE_BLOCKED_CAPABILITY`

## 1. Purpose and parent/child responsibility

HSAR Data Intelligence & Analytics converts approved raw/structured data into validated, reproducible and decision-useful insight. Its master skill is `hsar-data-analytics-orchestrator`; it owns dataset analysis and statistical interpretation through twelve specialist subskills.

HSO is the ecosystem control plane. It selects one primary owner, validates authority and compatibility, records source/provenance, orders handoffs, aggregates evidence and connects work to the roadmap. HSO does not execute dataset calculations or redefine statistical conclusions.

HSAR retains forensic evidence and assurance authority. The Data Analytics domain extends HSAR beyond plugin/system anatomy; it does not replace the forensic engine.

## 2. Two rosters are intentionally separate

| Roster | Members | Why retained |
|---|---|---|
| HSO core domain owners | SKILL ANALYZER; A.S.F.R.E.E; Evaluator Team; Skill Developer Orchestrator (SDO); AI Workflow Systems Orchestrator; PRE/RPEDS | Ecosystem ownership, method/forensics/evaluation/engineering/workflow and roadmap governance. |
| HSAR primary forensic spearheads | SKILL ANALYZER; Anatomi Prompt v3.0 / Octa-Prompt; A.S.F.R.E.E; AI Workflow Systems Orchestrator; Evaluator Team; SDO | Primary forensic, instruction-architecture, technical-analysis, workflow and implementation-review roles inside HSAR. |

Reconciliation:
- PRE/RPEDS is an HSO core owner and conditional HSAR specialist, not a seventh forensic spearhead.
- Anatomi Prompt v3.0 is an HSAR primary spearhead, not automatically an HSO core owner.
- The overlapping five roles preserve their distinct context-specific contracts.
- HSAR Data Analytics is a new HSAR domain route, not another HSO core owner or a seventh HSAR spearhead.

## 3. Ownership crosswalk

| System / skill | Owns | Does not own |
|---|---|---|
| HSO | Catalog, identity, provenance, one-primary-owner routing, permission preflight, handoffs, evidence aggregation and ecosystem roadmap state | Data calculations, metric interpretation or domain truth. |
| HSAR Data Analytics | Dataset analysis, source-to-result lineage, metric contracts, data-quality profiling, statistics, experiments, forecasting, BI analytics and reproducibility | General analytical method ownership or source-code/plugin forensics. |
| SKILL ANALYZER | General analytical methodology, method selection and cross-domain evidence reasoning | Dataset-engine execution ownership. |
| A.S.F.R.E.E | Technical anatomy/forensics of plugins, agents, scripts, APIs/MCP, source and dependencies | Canonical KPI and statistical truth. |
| Agent Skills Atlas Data Analytics | Foundational skill/method reference and capability patterns | Runtime SQL/Python services, live connector auth or case decision ownership. |
| GrowthForge Data Decision Intelligence | Business BI, financial/growth interpretation and business decision context | Rewriting metric contracts, data lineage or source access policy. |
| Plugin Agent Orchestrator | Agent design/build/deploy/operate and agent access lifecycle | General statistical analysis. |
| Agent Jailbreak Skill DS | Defensive prompt/tool/data-access threat assessment | Normal analytics execution or business conclusions. |
| CSO / Cortex | Supporting research, cognition and synthesis | Canonical numeric calculations. |
| Evaluator Team | Independent evaluation, challenge and acceptance recommendation | Self-approval of implementation. |
| SDO | Accepted source engineering, tests and release lifecycle | Independent final scoring of its own change. |

Conditional specialists are invoked only for distinct artifacts or controls. They are not an automatic committee.

## 4. P0–P4 roadmap

### P0 — Architecture & Governance Alignment

**Required work**
1. Reconcile and retain the two six-member rosters separately.
2. Define HSAR Data Analytics as a distinct domain and register the HSO route with explicit non-duplication rules.
3. Freeze boundaries for SKILL ANALYZER, ASFREE, Agent Skills Atlas Data Analytics and GrowthForge Data Decision Intelligence.
4. Approve the versioned data-case schema, metric dictionary and lineage contract.
5. Approve least-privilege/read-only access, purpose limitation, source allowlists, PII minimization, classification, residency, retention/deletion and audit policy.
6. Name owners for metric definitions and changes.

**Gate:** ownership matrix and machine-readable schemas validate; metric/lineage contracts have named owners; read-only, PII, retention and access controls are explicit and fail closed.

### P1 — Core Data Analytics Engine

- CSV/XLSX/JSON/JSONL/Parquet ingestion.
- Read-only parameterized SQL for approved PostgreSQL/Supabase/warehouse sources with RLS preserved.
- Data profiling, quality checks, cleaning, transformations and join/row-count reconciliation.
- EDA, descriptive/inferential statistics and reproducible calculations.
- Snapshot/query/code/environment manifests and evidence registration.

**Gate:** calculations and queries match independently labelled ground truth within predeclared tolerances; replay reproduces outputs; unauthorized source writes are technically rejected.

### P2 — Data Modeling, BI & Experimentation

- Dimensional/semantic models; grain, keys, relationship cardinality and metric versioning.
- Dashboard and visual analytics.
- Cohort, funnel, retention and segment analysis.
- A/B testing, sample size/power, randomization integrity, confidence intervals, effect size, SRM and multiplicity.

**Gate:** dashboard metrics reconcile to the canonical dictionary and source query; experiment results survive independent statistical review.

### P3 — Advanced Analytics & Prediction

- Causal inference with explicit estimand and identification assumptions.
- Predictive models and time-series forecasting.
- Scenario/sensitivity analysis.
- Temporal holdout, backtesting, calibration, uncertainty and drift.
- Contextual bias/fairness evaluation.

**Gate:** models are compared with predeclared baselines on untouched holdout data; calibration, uncertainty, leakage and confounding checks are recorded.

### P4 — Continuous Analytics Intelligence

- Freshness and data-quality monitoring; anomaly detection and scheduled analytics.
- Lineage reconciliation and dashboard/metric drift monitoring.
- Named-host evidence synchronization.
- Independent acceptance, recovery, checkpoint and replay.

**Gate:** named-host jobs run repeatedly; independent read-back and replay succeed; injected failures recover; evidence integrity and budgets pass.

## 5. Three separate capability maturity states

Apply the exact status to each skill, dependency, route and phase:

1. `CAPABILITY_SPECIFIED`: architecture, instructions and contracts exist. This does not prove implementation.
2. `CAPABILITY_IMPLEMENTED_TESTED`: implementation and identified tests pass in a named environment/revision. Static contract tests do not imply live SQL, Python or host invocation.
3. `CAPABILITY_INDEPENDENTLY_VERIFIED_PRODUCTION`: production evidence, named-host receipts, permission/security proof, independent replay/review and separate acceptance exist.

Never infer a higher state from a lower one. Track the detailed sub-states separately: `DESIGNED`, `PACKAGED`, `PROVISIONED`, `CONNECTED`, `PERMISSION_VERIFIED`, `INDEXED`, `CALLABLE`, `INVOKED`, `TESTED`, `HOST_TESTED`, `DEPLOYED`, `INDEPENDENTLY_VERIFIED` and `PRODUCTION_READY`.

## 6. Acceptance suite and benchmark

The HSAR 0.6.1 package defines twenty acceptance cases; all remain `NOT_RUN` until a real harness emits evidence. The mandatory cases include duplicate join, missing values, wrong denominator, wrong time window, Simpson's paradox, survivorship bias, data leakage, confounding, multiple testing, forecasting drift, reproducibility and unauthorized write. Additional cases cover power/SRM, outlier handling, lineage, PII, dashboard reconciliation, causal assumptions, freshness drift and forecast baselines.

The benchmark protocol requires independently labelled/adjudicated ground truth, blind holdout, transparent baselines, frozen source/revision/environment and a separate evaluator. Measure:
- precision, recall, F1, false-negative count/rate;
- root-cause and methodology-selection accuracy;
- claim-to-evidence alignment;
- calculation correctness, query correctness and denominator validity;
- statistical correctness and false causal conclusion rate;
- reproducibility, recommendation impact and resource/cost/time.

Critical false negatives, unauthorized writes, privacy breaches, holdout contamination and unsupported causal claims are hard gates; do not bury them in an aggregate score.

A set of six opinions produced by one model is one reviewer, not six. Independent agent review requires distinct host-native invocation receipts, identities, versions and sealed first-pass outputs.

## 7. HSO route and current execution blocker

The HSO catalog adds `hsar` as a 26th plugin identity and registers `plugin.data_analytics` with the single primary owner `hsar`.

The route action is `plugin.skill.invoke.remote-mcp.hsar-data-analytics`. This action is intentionally **not** added to `catalog/hso-runtime-capabilities.json`, because no dedicated HSAR host adapter, endpoint, auth/authorization contract or successful host invocation receipt has been provisioned. HSO must therefore return `BLOCKED_CAPABILITY`; it must not silently fall back to SKILL ANALYZER or invent a live dispatch.

Before enabling that action, require: named endpoint and transport; OIDC/service identity; least-privilege policy; secret-manager binding; tool discovery and source pin; scoped approval/nonce/replay protection; timeout/idempotency/recovery; read-only data policy; signed host-native invocation receipt; independent read-back and acceptance.

## 8. Current state at HSAR 0.6.1

- **Specified:** yes. P0–P4, ownership boundaries, data case/metric/lineage schemas and benchmark contract are in the HSAR package.
- **Implemented and tested:** package and static contract suite only. This is not evidence that the P0 analytics runtimes are provisioned or that analysis executes on live data.
- **Independently verified in production:** no. No dedicated HSO-to-HSAR host invocation or production analytics receipt exists.
- Five P0 dependencies (read-only SQL connector, file reader, Python analytics runtime, profiling engine, reproducible runner) remain `NOT_PROVISIONED`.
- P1/P2/P3/P4 services remain `NOT_PROVISIONED` until individually evidenced.

This contract is a roadmap and routing artifact, not an assertion that all phases are complete.
