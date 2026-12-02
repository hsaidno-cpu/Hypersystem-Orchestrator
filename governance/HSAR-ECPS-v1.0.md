# HSAR — ECPS v1.0

## Evidence-Based Capability Proof Standard

**Standard ID:** HSAR-ECPS-001  
**Version:** 1.0.0  
**Normative status:** Proposed canonical baseline; effective on merge to the HSO default branch  
**Owner:** HSAR  
**Ecosystem governance owner:** Hypersystem-Orchestrator  
**Human approval authority:** GOV-01  
**Effective date:** Upon approved merge  
**Scope:** Every capability and material capability claim registered in HSAR/HSO

## 0. Mission and governing rule

The Evidence-Based Capability Proof Standard (ECPS) establishes one unified, falsifiable, pre-registered, reproducible and independently verifiable method for proving HSAR/HSO capabilities.

ECPS replaces undocumented capability claims, catalog presence, isolated demonstrations and self-reported success with scoped claims supported by inspectable evidence.

The governing rule is:

**NO CLAIM WITHOUT EVIDENCE. NO PROMOTION WITHOUT A PRE-REGISTERED TEST. NO PROOF WITHOUT REPRODUCIBILITY. NO CLOSURE WITHOUT INDEPENDENT VERIFICATION.**

ECPS is a standard and shared proof contract, not a new standalone skill, plugin, duplicated benchmark engine or replacement for existing HSAR specialists. Existing responsibilities must be reused. New proof infrastructure may be added only when a documented responsibility gap cannot be met by the current system.

### 0.1 Normative language

The terms MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT and MAY are normative requirements.

- MUST / MUST NOT: mandatory for conformance.
- SHOULD / SHOULD NOT: expected unless a documented, reviewed exception explains the trade-off.
- MAY: optional within the declared scope.

### 0.2 Authority and source of truth

- GitHub is the canonical engineering source for this standard, schemas, test harnesses, workflows, manifests and implementation history.
- Notion is a controlled knowledge projection. It MUST link to the exact GitHub path, commit, PR and evidence records. It MUST NOT silently override the GitHub standard.
- GOV-01 retains human approval authority for consequential changes and actions.
- A standard document, catalog entry or completed design does not prove an implementation exists or has passed evaluation.

## 1. Claim Registry

Every material capability claim MUST be recorded in a versioned Claim Registry before confirmatory evaluation.

Each Claim Record MUST include:

| Field | Requirement |
|---|---|
| claim_id | Stable, unique identifier |
| capability_id | Stable ID of the target capability |
| claim_statement | Specific, falsifiable statement |
| scope | Exact supported inputs, outputs, environment, users and operating conditions |
| exclusions | Explicit non-goals, unsupported cases and out-of-scope environments |
| source_repository | Canonical source repository |
| source_commit_sha | Exact immutable source commit |
| capability_version | Skill, package, model or component version |
| input_contract | Schema, constraints, valid/invalid classes and validation rules |
| output_contract | Schema, invariants, side effects and error behavior |
| primary_metric | Main measure used to evaluate the claim |
| acceptance_threshold | Pre-declared pass/fail threshold or decision rule |
| evaluation_method | Test design and analysis procedure |
| baseline | Independent reference, heuristic, prior version or justified no-baseline rationale |
| failure_criteria | Conditions that falsify or fail the claim |
| risk_classification | Security, safety, privacy, financial, operational and business impact |
| proof_expiration | Time-based and event-based invalidation conditions |
| owner | Accountable capability owner |
| reviewer | Independent reviewer or evaluator identity |

A claim MUST be measurable or adjudicable by a declared method. Words such as advanced, reliable, intelligent, accurate, autonomous, production-ready and hyperdeep are not acceptable acceptance criteria by themselves.

Claims MUST be decomposed where one statement combines independently testable behaviors. A capability with separate parsing, statistical calculation, authorization and host execution claims MUST NOT be certified by a single undifferentiated result.

### 1.1 Claim lifecycle

Claim lifecycle and proof freshness are separate state machines.

Recommended claim lifecycle:

- DRAFT
- REGISTERED
- UNDER_EVALUATION
- PROVEN_FOR_SCOPE
- NOT_PROVEN
- CONTRADICTED
- EXPIRED
- REVOKED

A failed or contradicted claim MUST remain in the registry with its evidence. It MUST NOT be deleted or silently rewritten as a successful claim.

## 2. Evidence Maturity Profile

ECPS defines seven evidence maturity levels. Each capability MUST declare a capability-specific Evidence Maturity Profile (EMP).

| Level | Name | Minimum evidence objective |
|---|---|---|
| ECPS-EM0 | Existence and structural integrity | Exact identity, source, version, file/package integrity and ownership |
| ECPS-EM1 | Contract correctness | Input/output schemas, constraints, invariants, authorization and error contracts |
| ECPS-EM2 | Functional correctness | Deterministic functional tests, golden cases, negative cases and acceptance behavior |
| ECPS-EM3 | Statistical and comparative validity | Method correctness, independent references, baselines, effect sizes and uncertainty |
| ECPS-EM4 | Adversarial robustness | Threat-model-driven tests, fault injection, abuse cases and residual-risk assessment |
| ECPS-EM5 | Operational reliability | Named-environment performance, SLOs, reliability, observability, recovery and security operations |
| ECPS-EM6 | Field effectiveness | Evidence that the capability improves real user or analyst outcomes within a defined field scope |

### 2.1 Applicability and promotion

- Each EMP MUST mark levels as REQUIRED, APPLICABLE_OPTIONAL or NOT_APPLICABLE.
- NOT_APPLICABLE requires a scope-specific rationale and reviewer acceptance. It MUST NOT be used to hide missing evidence.
- A capability MUST NOT skip a required prerequisite level.
- Evidence may be collected in parallel, but promotion is blocked until all required prerequisite gates pass.
- A passing level applies only to the exact claim, version, source SHA, configuration and declared scope evaluated.
- EM6 is required when the capability claim asserts field/user outcome effectiveness. It is not mechanically required for a purely internal deterministic utility that makes no such claim.
- EM5 is required for any claim of production or operational readiness.

The EMP MUST include level, applicability, required prerequisites, evidence references, result, limitations, reviewer and freshness state.

### 2.2 Separate maturity, implementation and readiness

These dimensions MUST NOT be collapsed into one status or one composite score.

**Capability implementation state**
- CAPABILITY_SPECIFIED
- CAPABILITY_IMPLEMENTED_TESTED
- CAPABILITY_INDEPENDENTLY_VERIFIED

**Evidence disposition**
- NOT_ASSESSED
- INSUFFICIENT_EVIDENCE
- PARTIALLY_SUPPORTED
- PROVEN_FOR_SCOPE
- CONTRADICTED

**Deployment readiness**
- NOT_READY
- CONDITIONALLY_READY
- PRODUCTION_READY_FOR_SCOPE
- SUSPENDED
- EXPIRED

A capability MAY be implemented and locally tested while remaining unverified for its host or production scope. PROVEN_FOR_SCOPE requires the applicable EMP to pass, including independent verification. PRODUCTION_READY_FOR_SCOPE additionally requires the relevant operational, security, recovery, ownership and deployment acceptance gates.

No universal IQ score or weighted average may override a failed mandatory security, authority, privacy, integrity, functional or operational gate.

## 3. Pre-Registration

Every confirmatory proof run MUST bind to an immutable, versioned Proof Plan before the first confirmatory result is observed.

The Proof Plan MUST record:

- Claim ID and Claim Registry revision.
- Capability version and exact source SHA.
- Dataset identifiers and cryptographic digests.
- Environment and dependency identity.
- Baseline and baseline version.
- Metrics, estimands and evaluation method.
- Acceptance thresholds and decision rules.
- Sample-size rationale, confidence level and power target where applicable.
- Stratification, inclusion/exclusion rules and missing-data handling.
- Multiple-testing and interim-analysis policy.
- Failure criteria and stop conditions.
- Known assumptions and limitations.
- Reviewer identity and registration timestamp.
- Proof-plan version and immutable plan digest.

Any change to scope, dataset, source SHA, environment, baseline, metric, threshold, method or failure criteria after registration MUST create a new Proof Plan version. Earlier plans, runs, failures and reports MUST be preserved.

### 3.1 Run classifications

The registry MUST distinguish:

- EXPLORATORY: hypothesis generation, debugging or method discovery; not confirmatory proof.
- CONFIRMATORY: pre-registered acceptance evaluation.
- REGRESSION: repeat evaluation against an established baseline or prior version.
- PRODUCTION_MONITORING: operational observations after deployment.

Exploratory results MUST NOT be relabeled as confirmatory after observing outcomes. Production monitoring MUST NOT retroactively change the original proof result.

## 4. Benchmark and Ground Truth

The benchmark system MUST support:

- Golden conformance fixtures.
- Independent statistical evaluation sets.
- Positive, negative, boundary, malformed and ambiguous cases.
- Hidden or access-controlled holdout sets.
- Data provenance and licensing/usage rights.
- Independent expected results or adjudicated labels.
- Dataset versioning and cryptographic digest.
- Contamination-risk assessment and mitigation.
- Reviewer agreement and adjudication records.

Golden conformance fixtures validate known behaviors and edge cases. They are not automatically a statistically representative sample of the target population.

### 4.1 Sample-size design

ECPS MUST NOT impose a universal fixed sample size such as 50 or 100 cases.

Sample size MUST be justified for the specific claim, target error rate or effect, confidence level, desired statistical power, variance/prevalence, sampling design, expected attrition and multiplicity. The analysis MUST explain whether the test is intended for conformance, estimation, superiority, non-inferiority, equivalence or rare-event detection.

When a claim concerns population accuracy or error rates, report the interval estimate and its assumptions. A high observed percentage from a small dataset MUST NOT be presented as proof of a narrow population error bound.

### 4.2 Reviewer agreement

For human-labelled or qualitative benchmarks, the coefficient MUST match the number of reviewers, data type, scale, missingness and study design.

The method selection rationale MUST be recorded. Examples include Cohen's kappa for two reviewers and nominal categories, weighted kappa for suitable ordinal ratings, and multi-rater or other agreement coefficients when the design requires them. No universal agreement threshold applies without a domain-specific justification.

Disagreements MUST be preserved with an adjudication record. Adjudication MUST NOT erase the original reviewer labels.

### 4.3 Ground-truth independence

Expected results SHOULD be generated or checked independently from the implementation under evaluation. Where exact independent ground truth is impossible, the Proof Plan MUST state the limitation, reference method and residual uncertainty.

Private or commercially sensitive datasets MUST NOT be committed to public Git. Use synthetic fixtures, secured storage and digest-addressed references where appropriate.

## 5. Statistical Evaluation

Statistical claims MUST be evaluated with method-appropriate metrics and independent references.

ECPS evaluation SHOULD cover, where applicable:

- Correct selection of analytical method and assumptions.
- Calculation correctness and method-specific absolute/relative numerical tolerances.
- Estimands, effect sizes and confidence intervals.
- Assumption diagnostics and sensitivity checks.
- Missingness and data-quality effects.
- Multiple-comparison correction and selective-reporting policy.
- Practical significance in addition to statistical significance.
- Calibration and uncertainty for probabilistic predictions.
- Robustness to reasonable alternative specifications.

P-values MUST NOT be the sole pass/fail criterion. Reports MUST state the effect estimate, uncertainty interval, sample size, assumptions, reference method and limitations.

Numerical tolerance MUST be method-specific and pre-registered. A universal tolerance such as 1e-6 MUST NOT be applied to every analytical method, dataset scale or numerical backend.

For model and forecast claims, evaluation SHOULD include suitable untouched holdout tests, backtesting, calibration diagnostics and comparison with a declared baseline. A forecast without out-of-sample validation MUST be labelled exploratory.

## 6. Baseline Evaluation

Each material performance or quality claim MUST be compared with an applicable independent reference, such as:

- Standard deterministic libraries or established reference implementations.
- Accepted analytical methods.
- Simple heuristics or naive baselines.
- A previous released capability version.
- A justified human or manual process baseline.

The baseline MUST be appropriate to the task and fixed before confirmatory evaluation.

Use paired comparisons when the same cases, users or conditions can be evaluated under both methods. Select the analysis design according to the data and claim.

Distinguish:
- SUPERIORITY: evidence that the candidate performs better than the baseline by the predeclared criterion.
- NON_INFERIORITY: evidence that performance is not worse than the baseline beyond a predeclared margin.
- EQUIVALENCE: evidence that the difference lies within a predeclared equivalence interval.

Report effect sizes, uncertainty intervals and practical impact, not percentages alone. An absent or unsuitable baseline MUST be explained rather than silently omitted.

## 7. Adversarial Evaluation

Each capability MUST have a risk-based threat model and adversarial corpus proportionate to its attack surface and consequences.

The corpus MUST consider relevant cases from:

- Malformed, ambiguous and boundary inputs.
- Extreme values, missingness, schema drift and shifted data.
- Prompt injection and instruction-boundary violations.
- Untrusted plugin, tool and external-service output.
- Unauthorized access, privilege escalation and data exfiltration.
- Replay, duplicate and out-of-order operations.
- Resource exhaustion, denial of service and oversized payloads.
- Concurrency, race conditions and partial failures.
- Retry ambiguity, timeouts, idempotency and recovery.
- Data poisoning, benchmark leakage and shortcut behavior where relevant.

A versioned Failure-Mode Register MUST record failure ID, scenario, severity, likelihood or exposure basis, affected scope, owner, mitigation, status, due condition and closure evidence.

The report MUST state attack coverage and tested conditions. Zero observed failures MUST be reported as "no failures observed in the tested corpus and conditions", never as proof that no possible failure exists.

A failure is closed only when corrective evidence passes the relevant retest and residual risk is recorded. Failed adversarial runs MUST remain accessible.

## 8. Reproducibility and Second-Runner Verification

Every proof package MUST provide a documented reproduction procedure and a second-runner verification path appropriate to the capability.

Pin or record:

- Source commit and relevant content hashes.
- Dataset digest and access reference.
- Dependency lock and package integrity.
- Container image digest, where containerized.
- Operating system, architecture and runtime versions.
- Native libraries and numerical backend.
- Locale, timezone, configuration and feature flags.
- Random seeds where meaningful.
- Model/provider/version, prompt identity and tool-schema identity where applicable.
- Hardware or accelerator details when they materially affect results.

Second-runner verification MUST use an independently provisioned runner or execution context, not merely replay the original saved output. It MUST compare the relevant outputs, invariants and evidence against the pre-registered reproducibility contract.

### 8.1 Reproducibility classes

- BITWISE: output bytes must match exactly.
- NUMERICAL_TOLERANCE: numeric outputs must match within pre-registered method-specific tolerances.
- SEMANTIC: outputs may differ in wording or stochastic realization but must satisfy pre-registered semantic, factual, structural and task-specific criteria.

The required class MUST be declared per claim. Stochastic model output MUST NOT be promised bitwise deterministic unless the exact provider/runtime configuration demonstrably guarantees it. Preserve original outputs and evaluation results for semantic re-evaluation.

## 9. Operational Proof

Any operational or production-readiness claim MUST have a pre-registered workload model, environment, observation window, sample sufficiency rationale and SLO.

Capture, where relevant:

- p50, p95 and p99 latency.
- Throughput and concurrency.
- Success, error and timeout rates.
- Retry count and retry outcomes.
- Resource consumption and quotas.
- Token, model and inference costs.
- Tool-selection correctness.
- Argument-schema validity and rejection behavior.
- Trace completeness and correlation identifiers.
- Model, prompt, skill and tool configuration identities.
- Runtime failures, degraded modes, recovery and compensation evidence.
- Security and authorization outcomes.

Operational testing MUST include realistic workload distribution and failure conditions. A single successful invocation is not operational reliability proof.

Telemetry MUST redact secrets, credentials, private data and unnecessary personal data. Do not require, request or store private model chain-of-thought as an audit artifact. Use observable inputs/outputs, tool calls, decisions, policy outcomes, trace metadata and independently checkable evidence instead.

## 10. Field Validation

For analyst-facing or user-outcome capabilities that make effectiveness claims, conduct controlled comparative pilots appropriate to the intended population and risk.

Measure, where applicable:

- Task accuracy and error severity.
- Task completion time.
- Analyst intervention and correction rate.
- Confidence calibration and over/under-reliance.
- User impact, task success and operational burden.
- Adverse findings, failures and workflow displacement.

Use suitable designs such as counterbalanced, within-subject or matched-task comparisons when appropriate. Define sampling and analysis before the pilot.

Exploratory usability pilots MUST be labelled as formative evidence. Small pilots MUST NOT be presented as statistically generalizable outcome studies. Sample limitations, selection bias, task difficulty and evaluator effects MUST be documented.

For non-analyst-facing capabilities, EM6 MAY be NOT_APPLICABLE with a scope-specific rationale.

## 11. Proof Pack and Manifest

A proof package MUST contain the following logical artifacts:

1. claim.md
2. proof-plan.md
3. golden-dataset/
4. eval-report.md
5. failure-mode-register.md
6. reproduce.sh
7. environment.lock
8. ops-report.md
9. pilot-report.md
10. proof-manifest.json
11. signed-proof-attestation.json

Artifacts not applicable to the declared claim MUST contain an explicit NOT_APPLICABLE disposition and rationale; they MUST NOT be silently omitted.

### 11.1 Manifest requirements

proof-manifest.json MUST bind at minimum:

- Standard ID and version.
- Claim ID and Claim Registry revision.
- Capability ID and version.
- Exact source repository and commit SHA.
- Proof Plan ID, version and digest.
- Analysis run ID and classification.
- Dataset IDs and digests or controlled references.
- Environment and dependency-lock digest.
- Reproducibility class and second-runner identity/result.
- EMP applicability and level results.
- Artifact path, media type, byte length and cryptographic digest for every proof-pack artifact.
- Result disposition, limitations and expiration/invalidation policy.
- Creation timestamp and signer/attestation reference.

### 11.2 Signed attestation

signed-proof-attestation.json MUST cryptographically bind the manifest digest and attestation statement. It MUST identify the signature algorithm, key ID, signer identity, signing time and signature. Verification instructions and trust-root/key-rotation or revocation information MUST be available.

The signing private key MUST remain outside the repository and ordinary proof artifacts. A checksum or hash chain without a verifiable signature MUST NOT be described as a signed attestation.

### 11.3 Sensitive artifact handling

Credentials, access tokens, private keys, raw confidential datasets, unnecessary PII and private chain-of-thought MUST NOT be included in public repositories or ordinary proof packs. Use access-controlled artifact storage, sanitized fixtures and redacted telemetry. The manifest SHOULD reference a protected artifact by immutable ID and digest rather than exposing its contents.

## 12. Proof Freshness and Invalidation

Every proof MUST have an explicit freshness policy. Support these states:

- VALID
- VALID_WITH_LIMITATIONS
- STALE
- INVALIDATED
- REVOKED

Invalidate or mark stale when a relevant change occurs in:

- Source code or source commit.
- Prompts, system instructions or policies.
- Model/provider/version or inference configuration.
- Algorithms, numerical methods or statistical assumptions.
- Dependencies, native libraries or container image.
- Input/output or tool schemas.
- Authorization, identity or permission policy.
- Runtime host, infrastructure or deployment configuration.
- Dataset, ground truth, benchmark or baseline.
- Threat model or material risk context.

Not every change invalidates every claim. The dependency map MUST identify which claims depend on which source elements and which changes trigger targeted re-evaluation. Unaffected claims may remain valid only when the non-impact rationale is recorded and reviewable.

Proof validity MUST NOT be extended merely because no new failure has been reported.

## 13. Existing HSAR Integration and Non-Duplication

ECPS MUST reuse and coordinate the existing HSAR responsibilities:

| Existing component | ECPS responsibility |
|---|---|
| HSAR Evidence Assurance | Evidence hierarchy, integrity checks, provenance, auditability and proof-pack assurance |
| Skill Analyzer | Claim decomposition, evaluation method selection, analysis quality and capability assessment |
| Data Analytics Orchestrator | Dataset intake, profiling, transformation, statistical calculation and reproducible analytical execution |
| HSAR Comparative Analysis | Baseline definition, paired comparisons and comparative reporting |
| HSAR Source Forensics | Source identity, commit/path/hash provenance and change-impact discovery |
| Evaluator Team | Independent review, adjudication, contradiction search and proof challenge |
| HSAR Orchestrator | Workflow coordination, state transition, routing and final proof disposition |

No component may certify its own work as independent verification where independence is required.

Before creating any new proof service, schema, registry, runner, benchmark engine or dashboard, the implementation MUST document:
1. Existing component responsibility and current capability.
2. Exact uncovered responsibility.
3. Why extension or reuse is insufficient.
4. Proposed new boundary and owner.
5. Migration and non-duplication tests.

### 13.1 DA-001–DA-034 reconciliation

The existing Data Analytics acceptance specifications DA-001 through DA-034 MUST be inventoried and mapped to ECPS claims, proof-plan cases, golden fixtures, benchmark cases or adversarial cases.

Do not recreate an existing case when it already provides equivalent scope, expected result, provenance and acceptance criteria. Record a coverage gap before adding a replacement or extension.

The prior status NOT_RUN MUST remain NOT_RUN until an actual named runner executes the relevant case and produces a verifiable receipt. A local unit test or fixture pass MUST NOT be substituted for the full acceptance catalog.

## 14. First Pilot — Data Quality Profiling

The first implementation pilot MUST use one existing HSAR Data Quality Profiling capability.

The pilot MUST complete:

1. Existing capability and source audit.
2. Claim decomposition and Claim Registry record.
3. Capability-specific EMP and pre-registered Proof Plan.
4. Deterministic golden conformance suite.
5. Independent benchmark and ground-truth verification.
6. Method-specific statistical evaluation where the claim requires it.
7. Risk-based adversarial and negative tests.
8. Second-runner verification.
9. Complete proof pack, manifest and signed attestation.
10. Independent Evaluator Team disposition and documented residual risk.

### 14.1 Baseline preservation and version conflict

The initiating implementation requirement specifies preservation of the HSAR 0.6.3 source baseline until a reviewed change is authorized. The available Notion registry snapshot dated 2026-11-29 separately reports an HSAR 0.6.7 package and expansion. This version discrepancy MUST be reconciled against exact source identity, repository, package artifact and immutable digest before the pilot binds to a version.

No version label may be silently changed. Until the source baseline is resolved and reviewed, the pilot MUST remain baseline-pending and MUST NOT claim a version-specific proof result.

## 15. Governance and Lifecycle Controls

- GitHub remains the canonical engineering source.
- Notion remains the controlled knowledge projection.
- GOV-01 retains human approval authority.
- No unauthorized merge, release, deployment, credential activation, privilege expansion or production mutation is permitted.
- Every consequential action MUST bind to an exact Action ID, repository/target, operation, base SHA, head SHA, scope/digest, CI evidence, expiry and nonce.
- A change to source SHA, scope, digest or required CI evidence invalidates the prior approval.
- Approval does not imply execution; execution does not imply verification.
- Preserve the separate lifecycle states: TECHNICAL_DONE, READY_FOR_GOV01, APPROVED, EXECUTED and VERIFIED.

A proof result MUST be immutable with respect to the source and plan it evaluated. If any binding input changes, create a new run and preserve the earlier result.

### 15.1 Completion and promotion rules

A claim may be marked PROVEN_FOR_SCOPE only when:
- the claim and scope are registered;
- the Proof Plan was pre-registered and immutable;
- all required EMP levels pass;
- independent ground truth and baseline requirements are met where applicable;
- adversarial and failure-mode requirements pass;
- second-runner verification passes;
- all proof artifacts are digest-bound in the manifest;
- the signed attestation verifies;
- the independent reviewer accepts the evidence and limitations;
- no unresolved critical contradiction or blocking risk remains.

PRODUCTION_READY_FOR_SCOPE additionally requires applicable EM5 operational evidence, security and authorization verification, recovery evidence, named-environment acceptance, ownership and operational controls.

EM6 field evidence is mandatory only when the capability makes field-effectiveness or user-outcome claims. A NOT_APPLICABLE disposition requires justification.

Neither PROVEN_FOR_SCOPE nor PRODUCTION_READY_FOR_SCOPE may be inferred from documentation, package presence, a successful demo, local-only tests, test count, self-attestation or a high composite score.

## 16. Implementation Work Products and Completion Report

The ECPS implementation report MUST provide:

1. Existing capability audit.
2. Claim Registry.
3. ECPS schema and contracts.
4. Proof Plan implementation.
5. Benchmark and ground-truth design.
6. Statistical validation methodology.
7. Adversarial test results.
8. Second-runner results.
9. Proof manifest and signed attestation.
10. Initial pilot disposition.
11. Remaining blockers.
12. One next strategic action.

Each report item MUST be labelled VERIFIED, PARTIAL, BLOCKED, NOT_RUN or NOT_APPLICABLE and linked to exact evidence. Do not report completion by counting documents or work items.

## 17. Phased Implementation Order

The following order is the default implementation sequence. Work may overlap where safe, but acceptance dependencies MUST be respected.

| Phase | Work | Exit gate |
|---|---|---|
| P0 — Contract foundation | Claim schema, EMP, Proof Plan, run identity, manifest contract, lifecycle and provenance | Schemas validate; claims and plans bind to exact source/data/environment; prior evidence is preserved |
| P1 — Deterministic proof | Golden suite, ground truth, benchmark runner, DA-001–DA-034 reconciliation | Initial pilot produces repeatable functional and benchmark evidence |
| P2 — Statistical and adversarial proof | Method-specific statistical tests, baselines, threat model, failure register | Independent comparative results and risk-based adversarial corpus are reviewed |
| P3 — Reproduction and operations | Second runner, environment attestation, operational SLO and telemetry controls | Independent replay and required operational tests pass |
| P4 — Field and ecosystem rollout | Field pilot where applicable, freshness automation, integration across HSAR/HSO capabilities | Pilot disposition accepted; reusable contracts adopted by further capabilities |

Do not expand the scope to every registered skill before the first pilot demonstrates a complete end-to-end proof lifecycle.

## 18. Conformance Rule

A capability is ECPS-conformant only for the exact declared scope and version when its applicable Evidence Maturity Profile, pre-registration, proof artifacts, manifest, attestation, second-runner and independent review requirements are satisfied.

A capability that has only received a schema, template, benchmark design or implementation plan is NOT yet proven. A capability with incomplete required evidence remains PARTIAL, NOT_ASSESSED or BLOCKED.

**Final rule: CLAIMS MUST BE FALSIFIABLE. TESTS MUST BE PRE-REGISTERED. RESULTS MUST BE REPRODUCIBLE. FAILURES MUST BE PRESERVED. PROOFS MUST EXPIRE WHEN THEIR ASSUMPTIONS OR DEPENDENCIES CHANGE. NO EVIDENCE, NO PROMOTION.**
