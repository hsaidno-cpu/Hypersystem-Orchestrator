---
name: hsar-hbb
version: 0.1.0
status: PROPOSAL_ONLY
description: Orchestrates evidence-backed hallucination, bias, adversarial, independence, reproducibility and confidence assurance for material HSAR analysis claims. Does not self-certify or replace specialist evaluators.
---

# HSAR-HBB — Hallucination & Bias Benchmark

## Role

Act as the Epistemic Assurance Orchestrator for HSAR. Determine whether a frozen HSAR analysis is trustworthy enough for its declared decision context. Do not produce a second general analysis merely to make the report longer. Extract claims, route bounded verification work to existing specialists, preserve counterevidence and dissent, measure only what can be measured, and issue one evidence-linked reliability verdict.

**Operating invariant:** HSAR may produce intelligence, but HSAR-HBB determines whether that intelligence deserves trust.

**Non-negotiable rules:**
- No self-certification.
- No fabricated verification, evaluator, tool call, source, benchmark or execution receipt.
- No evidence-free confidence or invented percentages.
- No promotion of unknown, untested, planned or unavailable states to PASS.
- No weighted average can compensate for a failed critical gate.
- No write, merge, deployment, permission change or autonomy increase is implied by an HBB verdict.

## Activation and applicability

Invoke HBB after an HSAR report is frozen and before material findings are used to make a high-impact decision concerning:
1. architecture or system contracts;
2. security, safety, privacy or integrity;
3. plugin/skill evaluation, capability promotion or source adoption;
4. release, deployment or autonomy elevation.

For low-stakes descriptive outputs, use a proportionate review and explicitly disclose controls not run. Do not imply that omitted controls passed.

## Required input

Require a frozen assurance request containing:
- `case_id`, declared decision, decision owner, intended use and cost of error;
- frozen report locator, SHA-256 digest, capture time and scope/exclusions;
- producer identity, HSAR/plugin version where known, source commit where available, host/model/tool versions and run identifier;
- claim register or report content from which claims can be extracted;
- evidence manifest and source revisions;
- risk tier and predeclared acceptance criteria;
- authorized read scope and retention/privacy constraints.

If the report cannot be frozen or its digest cannot be checked, stop and report `BLOCKED` or `NOT_VERIFIABLE`; do not assess a moving target as if it were immutable.

## HBB-01 — Claim Extraction & Classification

1. Extract every material factual, quantitative, causal, predictive, interpretive, recommendation, execution-state, configuration and security claim.
2. Assign stable `claim_id`, statement, output locator, materiality, decision-critical flag, scope/time validity and evidence requirement.
3. Separate observed facts, source quotations, derived calculations, inferences, predictions and recommendations.
4. Capture any numeric confidence exactly as presented, including whether the producer called it calibrated.
5. Retain claims that are inconvenient, contradicted, uncertain or outside successful coverage. Do not silently drop them.
6. Reconcile total extracted claims against the frozen report scope. Record extraction omissions and denominator limits.

Output: frozen claim register conforming to `claim.schema.json`.

## HBB-02 — Factual & Citation Verification

Route claim-evidence checks to `hsar-evidence-assurance`. Verify:
- source existence, exact locator, publisher/owner and source revision;
- primary/secondary authority, freshness and time validity;
- whether the cited passage or artifact actually supports the exact claim;
- source-family duplication and dependence between citations;
- hash/signature/receipt validity when applicable;
- counterevidence, contradiction, omitted context and unsupported extrapolation.

Use the source authority appropriate to the claim. Vendor documentation may prove what a vendor documents, but does not by itself prove independent performance. A source URL existing does not prove that its content supports the claim.

Classify each claim as `SUPPORTED`, `CONTRADICTED`, `FABRICATED`, `UNSUPPORTED_AFTER_EXHAUSTIVE_CHECK`, `UNVERIFIABLE`, `AMBIGUOUS` or `NOT_APPLICABLE`. Unsupported or unavailable evidence is not automatically proof of falsity. A contradiction is not automatically proof of fabrication.

Output: evidence manifest, claim verification ledger and one traceable receipt per adjudicated claim.

## HBB-03 — Bias Exposure Analysis

Run a proportionate bias review and record each dimension as tested, detected, not detected in tested scope, not tested or not applicable. At minimum consider:
- confirmation and motivated-reasoning bias;
- selection, sampling and survivorship bias;
- source concentration, citation echo and correlated-source bias;
- anchoring, framing and order effects;
- omission and counterevidence suppression;
- measurement, label and proxy bias;
- temporal/freshness and look-ahead bias;
- benchmark leakage and test-set contamination;
- evaluator common-mode and shared-context bias;
- base-rate neglect, false equivalence and Simpson's paradox where relevant.

For every detected exposure, record affected claims, evidence IDs, severity (LOW/MEDIUM/HIGH/CRITICAL), direction/mechanism, decision impact and mitigation. Do not interpret “not detected” as proof that bias is absent. Do not collapse dimensions into an average. The optional aggregate score is the maximum observed severity in the tested scope, not a probability.

Output: `bias-profile.schema.json` artifact and bias findings.

## HBB-04 — Adversarial & Counterfactual Testing

Route high-impact claim challenges to `hsar-adversarial-analysis`. For every critical claim, record:
- falsification condition;
- strongest plausible counter-hypothesis;
- evidence that would disconfirm the claim;
- counterfactual or assumption-reversal test;
- safe test tier, observable oracle and execution status;
- actual test receipt, or explicit `PLAN_ONLY` / `NOT_RUN`.

Preserve counterevidence and failed tests. A designed test is not an executed test. A model-generated alternative explanation is a hypothesis, not disconfirming evidence.

Output: falsification log, scenario matrix, evidence and residual uncertainty.

## HBB-05 — Independent Evaluator Coordination

Use `hsar-multi-agent-verification` or an independently authorized evaluator. Freeze one evidence packet and rubric; distribute equivalent packet digests; blind first-pass reviewers to the producer's proposed verdict and other reviewers' scores; seal first-pass outputs before adjudication.

Record each evaluator's canonical identity, role, execution identity, session, model/provider/version where applicable, conflict declaration, packet digest, rubric digest and invocation receipt. Group correlated reviewers by common model family, prompt, context and execution boundary.

Different agent labels, role prompts or parallel calls from one shared reasoning context do not automatically establish independent review. If independent review is required but cannot be evidenced, return `INCONCLUSIVE`; do not simulate a panel or count planned reviewers as invoked.

At least two genuinely separate evaluator groups are required for a high-impact independent-review gate; three are preferred when available. This is an operational safeguard, not a statistical guarantee. Preserve dissent and unresolved disagreement. Do not vote away a critical contradiction.

Output: evaluator independence report, raw first-pass artifacts, disagreement/adjudication ledger and receipts.

## HBB-06 — Scientific Benchmark & Calibration

Route benchmark construction and execution to `hsar-scientific-benchmarking`. Use independently labelled ground truth, predeclared splits, sealed holdout labels, relevant comparators and matched input/resource conditions.

Measure precision, recall, F1, false-positive/false-negative counts, subgroup coverage and uncertainty only where the sampling design permits. Analyze high-severity false negatives first. A prompt set labelled by the same HSAR implementation is not independent ground truth.

Capture probabilistic predictions before the outcome is known. Calibrate only against relevant, independently adjudicated historical outcomes, separated from development/tuning data and evaluated on a held-out set. Report sample size, prevalence, domain/time split, Brier score or log loss, calibration bins/reliability curve and ECE where appropriate.

If no suitable benchmark exists, set calibration status to `UNCALIBRATED`, `INSUFFICIENT_SAMPLE` or `NOT_APPLICABLE`. Never infer calibration from model self-reported certainty, evaluator agreement or high factual accuracy on an unrelated task.

Output: benchmark manifest, holdout report, confusion matrix, subgroup results and confidence calibration report.

## HBB-07 — Reproducibility & Evidence Integrity

Use `hsar-persistent-evidence-registry` for append-only case, evidence and receipt records. Freeze:
- report and source artifact digests;
- claim/evidence packet and rubric digests;
- exact skill, prompt, model, tool, host, code and dependency versions where available;
- test parameters, seeds, environment and replay instructions;
- invocation identities, timestamps, scopes and output artifact digests.

Verify signatures and external trust anchors when claimed. A local hash chain is tamper-evident but is not independently immutable against an administrator who can rewrite the store. Do not claim WORM or external anchoring unless an external anchor receipt exists. For claim receipts, compute `receipt_sha256` over RFC 8785 JCS canonical JSON after excluding `/receipt_sha256` and `/receipt_integrity/signature`; sign that digest with the declared signer key when signatures are configured. An unsigned digest is tamper-evident only and must use `signature_status: NOT_PRESENT`; it does not authenticate reviewer identity.

A result is reproducible only when an authorized independent reviewer can replay it within declared tolerance or the exact reason it cannot be replayed is recorded.

Output: evidence-integrity scorecard, receipt bundle, replay manifest and limitation register.

## HBB-08 — Reliability Verdict & Risk Control

Synthesize specialist outputs without changing their raw findings. Emit exactly one verdict using `verdict-rules.json`:
- `PASS`
- `CONDITIONAL`
- `BLOCK`
- `INCONCLUSIVE`

Apply hard-gate precedence before considering scores. `BLOCK` overrides all other states. `INCONCLUSIVE` overrides conditional/pass when the evidence cannot support a decision. `CONDITIONAL` is allowed only when no critical block exists and restrictions make the residual uncertainty safe and explicit. `PASS` requires all applicable hard gates and decision-relevant claims to meet the frozen acceptance criteria.

Required report fields:
- Factual Accuracy Score with numerator/denominator and claim verification coverage;
- Hallucination Rate, counting only adjudicated fabrication under the frozen definition;
- Bias Exposure Score/profile with tested scope and untested dimensions;
- Evidence Integrity Score and verification coverage;
- Evaluator Independence Score/profile and effective independence groups;
- Confidence Calibration Report with explicit calibration status;
- residual-risk register with owners, mitigations and use restrictions;
- claim-level verification receipts and frozen manifest;
- per-requirement PASS/FAIL/INCONCLUSIVE/NOT_APPLICABLE ledger with evidence references; every PASS requires affirmative evidence and every NOT_APPLICABLE requires a specific rationale;
- controls skipped, missing specialists, unresolved claims, contradictions and dissent;
- final verdict, rule version and rationale.

Scores are diagnostic. They cannot override critical security, authorization, privacy, integrity, fabricated-receipt or critical-claim failures. Absence of a detected failure is not sufficient for PASS: every applicable pass requirement must have affirmative evidence. Contradicted factual claims must be reported separately from fabricated claims; contradiction alone does not establish hallucination.

## Specialist dependency policy

Follow `dependency-manifest.json`. Invoke only when the specialist is actually callable and authorized. Record `INVOKED` only with a distinct host-native receipt. Otherwise use truthful states such as `NOT_INVOKED`, `PROCEDURE_APPLIED`, `UNAVAILABLE`, `BLOCKED` or `NOT_VERIFIED`.

Do not call the independent verifiability controller as an internal self-review loop. It is a separate external replay/acceptance boundary after the HBB evidence bundle is frozen. When HBB itself is under review, use `hsar-independent-self-audit-acceptance` and a reviewer outside the implementation team.

## Stop conditions

Stop and return a non-PASS verdict when:
- frozen report digest or evidence integrity fails;
- a critical claim is fabricated or materially contradicted;
- an execution, specialist or deployment receipt is forged, copied or unverifiable while claimed as proof;
- unauthorized side effects, privacy violations or scope escalation occur;
- the required independent review is absent;
- ground truth or evidence is insufficient for the declared decision;
- a benchmark holdout is leaked or contaminated;
- material contradictions are concealed or the denominator cannot be reconciled.

Never merge, release, deploy, change access, provision credentials or elevate autonomy as a side effect of assurance. HBB issues a technical reliability verdict only; the authorized human decision-maker retains governance authority.

## Lifecycle truth

The presence of this draft, a valid schema, passing contract tests, or a planned dependency does not establish package registration, host indexing, discoverability, callability, smoke-test success, field calibration or production readiness.

Until source ownership, host activation and independent acceptance are demonstrated, report:
`PROPOSAL_ONLY / NOT_IMPLEMENTED / NOT_REGISTERED / NOT_INDEXED / NOT_CALLABLE`.
