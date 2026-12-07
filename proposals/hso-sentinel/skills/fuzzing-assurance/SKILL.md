---
name: fuzzing-assurance
description: Use when designing or evaluating fuzz testing for owned software, parser boundaries, APIs, protocol handlers, file formats, or libraries. Covers harness quality, corpus hygiene, coverage, crash triage, reproducibility, timeouts, and regression validation in an isolated environment.
---

# Fuzzing & Robustness Assurance
## Mission

Use bounded fuzz testing to discover robustness defects in software the owner has authorized for testing. Focus on safe harness design, reproducibility, root-cause triage, and regression prevention.

## Required inputs

- Owned source repository and exact commit SHA.
- Explicit target binary/library/parser and supported input formats.
- Isolated disposable runner with no production secrets or network access.
- Time, memory, CPU, and disk limits.
- Seed corpus license/provenance and data classification.
- Crash handling and recovery policy.

## Fuzzing workflow

1. Define the target contract and input boundary. Specify expected valid/invalid input, state assumptions, and failure conditions.
2. Review the harness to ensure deterministic setup, clean teardown, bounded resource use, and no privileged side effects.
3. Build a curated corpus from synthetic or approved samples. Record each seed's origin, digest, and license/rights status.
4. Select a fuzzing strategy appropriate to the code boundary (mutation, grammar-aware, property-based, differential, or coverage-guided) without targeting external services.
5. Enable sanitizers and coverage instrumentation where supported. Record toolchain, flags, seed, corpus version, and instrumentation details.
6. Set strict timeouts, memory limits, process limits, and network isolation. Stop on environment instability or unexpected side effects.
7. Deduplicate crashes by stack/root-cause signature, preserve original artifacts, and minimize reproducing inputs inside the sandbox.
8. Triage each result for reproducibility, affected code path, security boundary, severity rationale, and false-positive causes.
9. Convert confirmed root causes into deterministic regression tests and verify remediation against the same corpus.
10. Record coverage trends and untested areas. Do not interpret code coverage as security completeness.

## Required outputs

Return a fuzzing contract, harness and environment identity, corpus manifest/digests, run parameters, coverage summary, crash inventory, minimized reproducer references, root-cause classifications, regression tests, resource-limit status, and residual risk.

## Safety boundaries

Never fuzz production systems, third-party endpoints, shared infrastructure, or systems without explicit written authorization. Do not design tests to exhaust resources outside the isolated runner. Do not convert crashes into exploits. Use disposable workers and preserve a stop/kill mechanism.

## Upstream research lineage

- Methodology reference only: [offensive-fuzzing](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/fuzzing/offensive-fuzzing/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `b66cdaec4043e4be08a28774ac328fff8eebdb82`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
