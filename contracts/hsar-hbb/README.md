# HSAR-HBB — Hallucination & Bias Benchmark

**Contract version:** 0.1.0  
**Lifecycle state:** `PROPOSAL_ONLY`  
**Execution state:** `NOT_IMPLEMENTED`  
**Runtime state:** `NOT_REGISTERED / NOT_INDEXED / NOT_CALLABLE / NOT_SMOKE_TESTED`  
**Package author/owner:** Hary Saidno (confirmed from the current HSAR Plugin Creator package metadata)  
**Canonical GitHub child repository:** NOT_IDENTIFIED  
**Parent integration owner:** Hypersystem-Orchestrator

## Purpose

HSAR-HBB is the proposed epistemic-assurance orchestration layer that evaluates whether material claims in an HSAR analysis are sufficiently supported, unbiased within the tested scope, reproducible and independently reviewable before those claims are used for consequential HSMART–HSO decisions.

> HSAR may produce intelligence, but HSAR-HBB determines whether that intelligence deserves trust.

> No self-certification. No fabricated verification. No evidence-free confidence.

HBB does not replace or duplicate existing specialist methods. It coordinates their contracts and synthesizes their evidence into one bounded reliability verdict.

## Architecture and ownership boundary

The logical flow is:

`HSAR Orchestrator → HSAR-HBB → Existing HSAR specialists → Independent Evaluation → HBB Reliability Verdict`

The existing specialist responsibilities remain with their canonical owners:

| Specialist | Reused responsibility |
|---|---|
| `hsar-evidence-assurance` | Claim-to-evidence mapping, provenance and integrity checks |
| `hsar-scientific-benchmarking` | Independently labelled ground truth, holdout benchmarks and measured quality |
| `hsar-multi-agent-verification` | Blind first-pass review, reviewer independence, disagreement and dissent |
| `hsar-adversarial-analysis` | Falsification, counterfactual and failure-hypothesis testing |
| `hsar-persistent-evidence-registry` | Append-only evidence, receipts, checkpoints and history |
| `hsar-independent-verifiability-assurance` | External replay and end-to-end independent verifiability |
| `hsar-independent-self-audit-acceptance` | Separate acceptance when HBB itself or an HSAR release is being audited |
| `hsar-analytics-methodology-assurance` | Conditional assurance for data, metrics, statistical and causal claims |

HSAR-HBB owns only the assurance case contract, routing policy, claim/evidence coverage orchestration, metric semantics, verdict rules and residual-risk synthesis.

## Parent/child repository boundary

The HSO parent repository owns cross-plugin contracts and ecosystem integration policy. Each child plugin repository remains canonical for its own implementation, skill source, package manifest, tests, license, version and release history.

The HSAR Plugin Creator package is confirmed as USER/PRIVATE, authored by Hary Saidno, version 0.6.7, current release `pluginrel_6b0b92883ac48191998d4926f3d4a0f7`. Its manifests do not declare a canonical GitHub source repository, and the HSAR Component Registry's Source Repository field is empty. Therefore the package author/owner is identifiable, but the canonical child repository and source commit are not. HSO PR #66 separately proposes catalog identity 26 with `source_state: pending_repository` and package version 0.6.1; that PR is not merged and its version metadata is stale against the current 0.6.7 package. PR #66 does not solve the missing source repository. As of this PR's frozen base SHA, HSAR is not in the default-branch HSO plugin catalog. This directory remains a **parent-side integration proposal and portable skill draft only**. It is not an HSAR source release, distributable package, accepted catalog registration, or runtime implementation.

Before source adoption:
1. Identify or provision the authorized canonical HSAR child repository.
2. Transfer/reconcile the portable `SKILL.md` and contracts into that child repository through its own branch and PR.
3. Pin the child source, version, license and commit in HSO only after owner and provenance verification.
4. Add an HSO catalog identity only through a separately reviewed catalog change.
5. Verify package registration, indexing, discoverability, callability and smoke-test receipts on the target host.

Do not copy this proposal directory into a runtime package or advertise it as activated.

## Eight responsibility contracts

| ID | Responsibility | Minimum output |
|---|---|---|
| HBB-01 | Claim Extraction & Classification | Frozen claim register |
| HBB-02 | Factual & Citation Verification | Claim verification ledger and receipts |
| HBB-03 | Bias Exposure Analysis | Dimension-level bias profile |
| HBB-04 | Adversarial & Counterfactual Testing | Falsification log |
| HBB-05 | Independent Evaluator Coordination | Evaluator independence and dissent report |
| HBB-06 | Scientific Benchmark & Calibration | Benchmark report and calibration status |
| HBB-07 | Reproducibility & Evidence Integrity | Verification receipts and replay manifest |
| HBB-08 | Reliability Verdict & Risk Control | Verdict, restrictions and residual-risk register |

Every responsibility must record its owner, input, output, execution state, evidence and acceptance condition. A planned or unavailable specialist is not an invocation.

## Contract contents

- `SKILL.md` — portable orchestration instruction draft.
- `dependency-manifest.json` — required and conditional specialist contracts, with honest version/readiness states.
- `claim.schema.json` — frozen report and material-claim register.
- `evidence.schema.json` — provenance-aware evidence manifest.
- `verification-receipt.schema.json` — claim-level adjudication and reviewer evidence.

Receipt digests use RFC 8785 JCS canonical JSON, excluding the digest field and signature bytes from the hash preimage. An unsigned SHA-256 digest is tamper-evident only; it does not authenticate the reviewer or host. A valid signature requires an independently trusted issuer/key policy.
- `bias-profile.schema.json` — tested bias dimensions and exposure levels.
- `reliability-verdict.schema.json` — standardized assurance output, including per-requirement PASS/FAIL/INCONCLUSIVE/NOT_APPLICABLE evidence ledger.
- `verdict-rules.json` — non-compensable gates and deterministic verdict precedence.
- `benchmark-protocol.md` — ground-truth, holdout, comparator and calibration protocol.
- `acceptance-suite.json` — contract-level adversarial and regression cases.
- `examples/` — valid synthetic fixtures; never treated as real benchmark evidence.

## Verdicts

- `PASS` — all applicable hard gates pass and evidence is sufficient for the declared use.
- `CONDITIONAL` — no critical blocker exists, but explicitly bounded non-critical limitations remain.
- `BLOCK` — a non-compensable integrity, security, authorization or critical-claim failure exists.
- `INCONCLUSIVE` — evidence, ground truth, sample design or independent review is insufficient to decide.

Precedence is `BLOCK > INCONCLUSIVE > CONDITIONAL > PASS`. Numeric scores never override a hard gate.

## Metrics and interpretation

Factual Accuracy, Hallucination Rate, Contradiction Rate, Evidence Integrity and Evaluator Independence are reported with numerator, denominator, coverage and status. Contradicted claims are not automatically counted as fabricated claims. Bias Exposure is a dimension-level profile with an optional maximum observed severity, not an unvalidated probability or average. Confidence Calibration is `UNCALIBRATED` unless it is measured against a relevant, independently adjudicated holdout outcome set.

An unverified claim is not automatically false. A contradicted claim is not automatically a hallucination. Hallucination is reserved for evidence-backed findings of fabrication, invented sources/receipts or claims confirmed as fabricated under the frozen protocol.

## Acceptance and release boundary

The included tests validate schemas, examples, contract consistency and verdict precedence only. They do not implement the HBB runtime, invoke specialists, prove independent evaluators, establish field accuracy, calibrate confidence, persist live receipts or activate a host.

HBB becomes a mandatory acceptance gate for high-impact HSAR analyses concerning:
- architecture and system contracts;
- security and integrity;
- plugin/skill evaluation and capability promotion;
- release, deployment and autonomy elevation.

Until a canonical HSAR source integration and G0–G4 acceptance are complete, the valid state is `PROPOSAL_ONLY`, not `ACTIVE`.
