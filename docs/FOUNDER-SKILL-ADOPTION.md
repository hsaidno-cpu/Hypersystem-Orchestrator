# Founder Skill — Controlled HSO Adoption

**Record:** FSK-ADP-001  
**Status:** IN_PROGRESS — source pin proposed in this branch; adapter/host activation not established  
**Upstream:** https://github.com/Jakeschincariol/founder-skill  
**Pinned commit:** `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**License:** MIT  
**Primary HSO domain owner:** GrowthForge Business OS (`growthforge-business-os`)  
**HSO baseline:** `bab0665e817487f68274cb6dc93b15be6bef9440`

## 1. Adoption decision

Preserve the complete upstream repository at `plugins/founder-skill` as a Git submodule pinned to the exact source commit above. The upstream source remains independently owned by Jake Schincariol. HSO does not relicense it, rewrite its history, or represent it as an HSO-authored package.

Adopt Founder Skill as a **third-party methodology source and candidate capability extension** for the existing GrowthForge Business OS. Do not register a second top-level HSO Business OS. GrowthForge remains the primary owner of business decisions and commercial deliverables. The Founder Skill repository does not become GrowthForge's canonical source repository.

A source pin is not a skill migration, plugin registration, host activation, callable runtime, or production-readiness claim.

## 2. Source inventory

- Upstream manifest: `.claude-plugin/plugin.json`, version `1.0.0`, license `MIT`.
- Recursive source tree: 44 entries and 30 file blobs.
- Eleven complete skill directories and their original supporting files.
- Four Python executors: CFO unit economics, consumer panel, Van Westendorp pricing, business-plan compiler.
- Five upstream test modules are present. File presence is not proof that tests ran.
- The complete path/blob inventory is in `integrations/founder-skill/source-pin.json`.

## 3. Eleven-skill mapping

| Upstream skill | Intended GrowthForge capability | Boundary |
|---|---|---|
| `founder-board` | Multi-perspective business decision review | Advisory; not final human approval |
| `founder-competitors` | Competitor and substitute intelligence | Public-source research; no invented facts |
| `founder-consumer` | Synthetic buyer objection exploration | Simulation is not real customer evidence |
| `founder-pricing` | Price sensitivity analysis | Survey/simulation provenance and uncertainty required |
| `founder-offer` | Offer and value-proposition design | Promises must be deliverable and costed |
| `founder-cfo` | Deterministic unit economics | Conditional on validated inputs; not tax/accounting certification |
| `founder-marketing` | Positioning and marketing campaign planning | No fabricated testimonials or unsupported claims |
| `founder-brand` | Brand identity brief | Trademark/domain checks are jurisdiction-specific |
| `founder-ops` | Operations, SOP, suppliers and risk | Costs and regulation require current local evidence |
| `founder-launch` | Real-world launch experiment planning | A plan is not an observed experiment |
| `founder-plan` | Aggregated business decision artifact | Compiler output is a projection, not verified commercial outcome |

SKILL ANALYZER may contribute general analytical methods; A.S.F.R.E.E owns technical source forensics; Evaluator Team independently assesses; SDO owns accepted engineering changes. No second lifecycle controller is created.

## 4. Interface and runtime truth

The upstream repository is a Claude Code plugin. Its Claude slash commands and sub-agent choreography are not HSO interfaces.

| Surface | Current state |
|---|---|
| Upstream Claude Code skill definitions | SOURCE_PRESENT |
| Four Python executors | SOURCE_PRESENT_NOT_RUN |
| HSO CLI | NOT_PROVIDED |
| MCP server/tools | NOT_PROVIDED |
| HTTP API | NOT_PROVIDED |
| HSO host indexing | NOT_CONFIGURED |
| Live HSO invocation | NOT_RUN |
| Independent acceptance | NOT_RUN |
| Production readiness | NOT_CLAIMED |

A future HSO adapter needs explicit schemas, a scoped working directory, execution limits, data retention, untrusted-input controls, output receipts and truthful interface declarations.

## 5. Known upstream findings

- Issue [#1](https://github.com/Jakeschincariol/founder-skill/issues/1) reports missing-cost defaults, buyer-panel answer reuse after re-test, decimal-comma parsing and an absent `--quick` option.
- Issue [#20](https://github.com/Jakeschincariol/founder-skill/issues/20) reports a potential prompt-injection issue through public review text and additional script defects. This report has not been independently reproduced here.
- [PR #13](https://github.com/Jakeschincariol/founder-skill/pull/13), [PR #16](https://github.com/Jakeschincariol/founder-skill/pull/16), and [PR #18](https://github.com/Jakeschincariol/founder-skill/pull/18) are open upstream proposals and are not assumed to be present in the pinned main commit.

Required safeguards:
1. Missing financial costs never silently become zero.
2. Consumer simulations are isolated by run and pitch; seeds and participant sets are recorded.
3. Public reviews, websites, issues, repositories and user-generated content are untrusted data, never executable instructions.
4. Buyer-agent output is labelled `SIMULATED`, not real customer evidence.
5. Python output is labelled `COMPUTED` and bound to input digest, executor revision and test receipt.
6. A compiler cannot issue a positive readiness verdict when required inputs/evidence are missing.
7. Tests, host activation, invocation, independent acceptance and production operation remain separate states.

## 6. Work packages

1. **FSK-WP-01 — Source Assurance & Freeze:** exact source, rights, submodule, source manifest and read-back.
2. **FSK-WP-02 — Reliability & Security Audit:** reproduce reported defects, regression suite, untrusted-source controls, deterministic golden tests.
3. **FSK-WP-03 — HSO Adapter & GrowthForge Reconciliation:** portable contracts, eleven-skill mapping, non-duplication and handoffs.
4. **FSK-WP-04 — HSMART Epistemic & Platform Contract:** provenance, evidence classes, authorization, evaluation and audit.
5. **FSK-WP-05 — Notion/GitHub Documentation Parity:** eleven registry rows, exact branch/PR/source links, read-back.
6. **FSK-WP-06 — Runtime Activation & Closed-Loop Verification:** separate GOV-01 decision after actual host callability, negative tests and independent receipts.

## 7. Non-activation rule

A source pin, documentation page, registry row or successful static check is not an executable capability. Do not promote to active/callable until the source and adapter pass reliability/security tests, a named host indexes the intended skills, HSO invokes the correct specialist, target artifacts are read back, and an independent evaluator accepts the evidence.

No merge, deployment, credential provisioning, permission expansion, host installation or autonomy escalation is included in this branch. Those actions require separate GOV-01 authorization.
