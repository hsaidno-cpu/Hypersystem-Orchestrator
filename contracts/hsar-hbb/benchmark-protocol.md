# HSAR-HBB Scientific Benchmark & Calibration Protocol

**Protocol version:** 0.1.0  
**State:** PROPOSAL_ONLY  
**Owner:** HSAR-HBB (proposed); independent benchmark governance remains separate from implementation ownership.

## 1. Objective and benchmark boundary

Measure whether an HSAR release or analysis workflow detects unsupported, contradicted and fabricated claims; exposes bias; preserves evidence provenance; and produces calibrated uncertainty where a suitable outcome set exists.

A prompt collection, model-generated answer key, self-labelled HSAR output or synthetic-only fixture is not an independent ground-truth benchmark. Synthetic fixtures validate contracts and edge cases; they do not estimate real-world accuracy.

## 2. Pre-registration

Before running the benchmark, freeze:
- capability under test, intended decision, target population and exclusions;
- claim taxonomy, severity/materiality rubric and decision thresholds;
- benchmark dataset version, sampling frame, case schema and digest;
- annotation and adjudication protocol;
- development, validation and holdout/test split;
- HSAR release/source digest, skill and prompt digests, model/provider/version, tools, host and environment;
- baseline comparator(s), resource budget and equivalent execution conditions;
- primary metrics, subgroup analyses, uncertainty methods and stopping rules.

Do not change criteria after viewing holdout outcomes. Any change creates a new protocol/dataset version and requires a fresh holdout.

## 3. Ground-truth construction

1. Use rights-cleared cases and source snapshots with immutable locators and time validity.
2. Include positive, negative, hard-negative, ambiguous, adversarial, temporal-drift and regression cases.
3. Stratify by claim type (factual, quantitative, causal, predictive, interpretive, recommendation, execution and security) and materiality.
4. Obtain at least two independent annotators for material labels. They must be blind to HSAR output and each other's labels before sealing.
5. Route disagreements to a third adjudicator who is blind to HSAR output. Preserve raw labels, rationales and dissent.
6. Record annotation instructions, annotator identities/roles, conflict declarations, inter-rater agreement and adjudication changes.
7. Keep test/holdout labels inaccessible to the implementation team until all outputs are sealed.

A ground-truth label must cite the appropriate oracle. An ambiguous case remains ambiguous; do not force a binary label for convenience.

## 4. Dataset partitions and leakage controls

Split by the true independence unit: source family, entity, event, time window or dependency pattern as appropriate. Do not randomly split near-duplicate claims from one source family across train and test.

- Development set: prompt, rubric and implementation iteration.
- Validation set: model/rubric selection and threshold tuning.
- Holdout/test set: one-time final evaluation after freeze.

Record exact split IDs and hashes. Search for source overlap, entity leakage, near-duplicate text, shared templates and benchmark memorization. A leaked holdout invalidates the benchmark result and triggers a hard block for any claimed benchmark acceptance.

## 5. Execution and comparators

Run HSAR and each named baseline on identical cases and equivalent permissions/resource budgets. A comparator must be relevant and version-pinned: previous HSAR release, deterministic rules baseline, human expert baseline or another justified method. Do not choose a deliberately weak baseline.

Freeze prompts, rubrics, model/tool/host versions, input packets and case order. Blind output identity where practical. Seal outputs before revealing labels. Repeat runs when stochasticity or model variance is relevant; record every run, failure, retry and exclusion.

## 6. Primary metrics

Report counts before percentages. Report contradicted factual claims separately from fabricated claims; contradiction alone is not a hallucination finding. A PASS verdict requires positive evidence for every applicable pass requirement, not merely an empty failure-signal set:
- TP, FP, TN, FN;
- precision, recall, F1 and false-negative rate;
- false-positive and false-negative counts by severity;
- factual accuracy and hallucination metrics using the definitions in `verdict-rules.json`;
- claim verification coverage and unresolved-claim rate;
- evidence provenance/integrity pass rate and citation support precision;
- bias exposure by dimension and subgroup;
- effective evaluator independence groups and disagreement;
- reproducibility/stability across repeated runs;
- measured latency, tool calls, compute and cost only when observed.

Report denominator, exclusions, sample size and subgroup coverage for every metric. Use `N/A` for zero/undefined denominators. Never treat uninspected claims as correct or omit them from the coverage denominator without an exclusion record.

## 7. Uncertainty intervals

Use confidence intervals only when the sampling unit and sampling design justify inference to a defined population. State the method and assumptions. Wilson or exact binomial intervals may be appropriate for proportions under the corresponding sampling assumptions; bootstrap intervals require a defensible resampling unit. A convenience set or correlated claims from one report does not become an independent random sample merely because it contains many rows.

For a complete finite claim set, report descriptive counts/proportions; do not add an inferential interval unless a population-sampling interpretation is justified.

## 8. Confidence calibration

Calibration applies only to probabilistic forecasts recorded before outcomes are known.

1. Use a relevant, independently adjudicated historical outcome set.
2. Separate calibration/development and final test splits by time/entity as appropriate.
3. Freeze predicted probabilities before revealing test outcomes.
4. Report Brier score or log loss, reliability curve/calibration bins and ECE where sample structure permits.
5. Report sample size, prevalence, domain and time range, missingness, binning rule and calibration version.
6. Re-evaluate under drift and after model, prompt, skill or domain changes.

No relevant labelled holdout means `UNCALIBRATED`. Insufficient data means `INSUFFICIENT_SAMPLE`. Do not derive calibration from self-reported model confidence, evaluator consensus, a high factual-accuracy score, or a benchmark that was used to tune the model.

## 9. Evaluator independence and agreement

Give independent evaluator groups identical frozen evidence packets and rubric digests. Use blind first-pass review and seal outputs before cross-review. Record canonical identity, execution identity/session, model/provider/version, shared context, conflict declaration and source overlap.

Compute raw disagreement and an appropriate reliability statistic only when sample structure and scale support it. Do not call simple percent agreement inter-rater reliability. Preserve dissent and investigate high spread. Distinct labels or agents sharing a single reasoning context are not independent groups.

## 10. Adoption rule

Adopt a new HBB capability only if:
- all predeclared hard guardrails pass;
- holdout quality improves against a justified comparator or meets a predeclared baseline;
- high-severity false negatives do not regress beyond the declared tolerance;
- no material subgroup/coverage regression is hidden;
- calibration claims pass on held-out adjudicated outcomes, if calibration is in scope;
- reproducibility and evidence receipts are complete;
- an independent evaluator and authorized human acceptance authority record their separate decisions.

A benchmark run can be `NOT_RUN`, `BLOCKED`, `INCONCLUSIVE` or `FAILED`. No synthetic suite pass may be promoted into field accuracy, live runtime readiness or production readiness.
