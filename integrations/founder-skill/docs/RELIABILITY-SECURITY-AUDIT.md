# Founder Skill Reliability & Security Audit

**Audit ID:** FSK-WP-02  
**Source:** `Jakeschincariol/founder-skill`  
**Pinned revision:** `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**Audit basis:** direct source inspection plus HSO adapter regression implementation  
**Status:** `RELIABILITY_TESTED_PASS / ADAPTER_SECURITY_CONTROLS_IMPLEMENTED / HOST_ADVERSARIAL_ACCEPTANCE_PENDING`

## Executive finding

The upstream package is useful as a methodology source, but its four Python executors must not be treated as production-grade HSO capabilities without a defensive boundary. Source inspection identified four material reliability defects and one reported, not yet reproduced, security concern. The HSO-side adapter adds fail-closed validation and execution isolation without modifying the third-party submodule.

This is an adapter-level remediation, not a claim that the pinned upstream implementation itself has been repaired.

## Findings

| ID | Component | Finding | Risk | HSO-side control |
|---|---|---|---|---|
| FSK-R01 | `unit_economics.py` | Missing `variable`, `fixed_monthly` or `startup` arrays can be treated as empty costs; numeric conversion does not consistently reject NaN/Infinity or negative costs. | Financial projections can be materially overstated or non-reproducible. | Require all three cost arrays explicitly; each line needs a cost; reject negative/non-finite values; require explicit currency and number locale; validate period, capacity and volume. |
| FSK-R02 | `van_westendorp.py` | Commas are removed indiscriminately. A decimal-comma string such as `6,50` can be read as `650`. | Pricing conclusions can be wrong by orders of magnitude. | Locale-aware parsing at the adapter edge; canonical numeric JSON is supplied to the upstream script; ambiguous locale strings are refused. |
| FSK-R03 | `panel.py` | Reinitializing a panel rewrites panel/persona state but leaves the answers directory in place; answer validity is bound to persona ID, not to the current pitch/customer/run digest. | Stale responses can leak into a later simulation and alter the apparent buy rate. | Every call gets a unique run ID and an ephemeral run directory. The OCI provider removes its temporary workspace after returning. No shared answer directory is reused. |
| FSK-R04 | `compile.py` | A positive verdict can be produced when CFO numbers exist but the buyer panel result is missing, because absent checks are simply not appended. | Missing required evidence can be mistaken for profitability/readiness. | HSO never trusts or forwards the upstream verdict. Its independent projection derivation returns `INCOMPLETE_INPUTS` when CFO or panel results are absent and never returns a business-readiness verdict. |
| FSK-S01 | Consumer / competitor research | Upstream Issue #20 reports possible prompt injection through public review content. This audit has not independently reproduced the reported exploit. | Untrusted public content might be misinterpreted as control instructions. | Public reviews, sites, issues, repositories, source skills and model outputs are data only. They cannot change policy, tool scope, routing, provenance or GOV-01 authority. OCI execution has network disabled and no secrets. |

Upstream Issue [#1](https://github.com/Jakeschincariol/founder-skill/issues/1) describes missing-cost defaults, stale answer reuse, decimal-comma parsing and a missing `--quick` option. Issue [#20](https://github.com/Jakeschincariol/founder-skill/issues/20) describes a possible prompt-injection path plus additional defects. Open upstream PRs [#13](https://github.com/Jakeschincariol/founder-skill/pull/13), [#16](https://github.com/Jakeschincariol/founder-skill/pull/16) and [#18](https://github.com/Jakeschincariol/founder-skill/pull/18) remain outside the pinned source; no upstream code is silently changed.

## Implemented adapter controls

1. **Input contract:** explicit `id-ID` or `en-US` locale, explicit three-letter currency, strict finite numeric parsing, positive selling price, explicit cost arrays, non-negative cost lines, ramp cardinality of 12 and volume/capacity boundaries.
2. **Pricing normalization:** at least five complete respondents, unique respondent IDs, correct four-field order and locale-normalized numbers before the upstream price-curve implementation is called.
3. **Run isolation:** consumer panel execution writes into a unique run-scoped temporary directory; no previous run's answers are visible to the current run.
4. **Evidence tagging:** panel output is tagged `SIMULATED`, with `real_customer_count = 0`; the pricing executor v1 accepts simulated answers only. Real observations must arrive through a separate HSMART evidence-ingestion path.
5. **Verdict firewall:** the upstream compiler verdict is retained only as untrusted display content and replaced in the adapter report. HSO projection states are `INCOMPLETE_INPUTS`, `PROJECTED_ECONOMICS_FAIL` or `PROJECTED_ECONOMICS_PASS`; even a projected pass retains `REAL_MARKET_VALIDATION_PENDING`.
6. **Execution isolation:** OCI container execution only; exact pinned and clean source checkout; digest-pinned image bound to a named host and approval scope; `--network=none`, read-only root/source/input mounts, ephemeral writable output, dropped Linux capabilities, no-new-privileges, process/memory/CPU/wall-clock/output limits. No host-Python fallback.
7. **Receipts:** input and result SHA-256, source commit, executor ID, sandbox posture, evidence class and explicit independent-verification/host-acceptance states.

## Regression coverage added

`tests/test_founder_skill_adapter.py` covers locale parsing, decimal-comma handling, non-finite and negative values, explicit cost inputs, panel SIMULATED labelling, unique run identifiers, respondent ordering/uniqueness, missing-panel fail-closed verdicts, simulation-versus-market separation, GrowthForge owner routing and no-host-fallback sandbox behavior.

The adapter regression suite has been added to the existing HSO unittest discovery path. Exact-head workflow run [#693](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/47979042018) passed: 301 HSO tests, including the Founder Skill adapter and contract-schema tests. The workflow also initialized the exact pinned Founder Skill submodule, verified SHA `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`, and ran all five upstream test modules: 29 tests PASS.

## Test execution boundary

- Upstream test modules exist in the pinned repository, but **their execution against the exact upstream tree has not yet been evidenced in this audit**.
- HSO's existing catalog-validation workflow checks out the parent repository with submodules disabled; it therefore does not execute the upstream submodule test suite.
- No HSO workflow or security policy was modified to bypass that existing boundary.
- The source-reported defects are inspected and guarded at the adapter interface; no claim is made that those defects have been fixed in the upstream files.
- Prompt-injection resistance still requires host-level adversarial testing; static documentation and unit tests are not an exploit-resistance certificate.

## Exit decision

FSK-WP-02 reliability acceptance is **PASS for the pinned upstream test suite and HSO adapter regression suite**: upstream 29/29 and HSO 301/301 passed on exact head `fed884a2387698b52c1319f8aef27cb47a22db15` in [run #702](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/47979869304). Security acceptance remains **PARTIAL**. Adapter-level fail-closed controls and negative tests exist, but the suspected prompt-injection path in upstream Issue #20 has not been independently reproduced or adversarially tested on the eventual AI host. Reproducible source-archive SHA-256 and independent security acceptance are also pending. Do not translate the reliability PASS into `PRODUCTION_READY`.
