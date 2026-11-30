# HSO Plugin Descriptor Audit

**Audit date:** 2026-11-30  
**Registry baseline:** HSO catalog and distribution registry revision 2026-11-28  
**Package evidence:** Plugin Creator file inventories and current release metadata read-back  
**Coverage:** 26 registered HSO catalog identities plus two private packages pending HSO registry reconciliation.

## Executive result

The ecosystem does **not** yet have a uniform per-plugin descriptor set. In the 26 registered identities inspected:

- 26/26 expose platform manifests (`plugin.json` and `.codex-plugin/plugin.json`); these are not dedicated orchestrator manifests.
- 21/26 have a root README; five lack it.
- 0/26 were found with a dedicated `orchestrator.manifest.json`.
- 0/26 were found with a package-level `SHA256SUMS` or release-archive checksum file.
- CLI/MCP documentation and architecture/verification docs are inconsistent; the inventory shows individual documents, not a complete common bundle.
- Test-file presence was recorded from inventories only. This audit did not execute each package's test suite.

Five packages without root README in the inspected inventory: Master Photo Restoration, AI Prompt Finder & Creator, People & Business Competency Academy, AI Workflow Systems Orchestrator, and Vibe Coding Mentor.

## Selected positive evidence

| Plugin | Evidence found | Remaining gap |
|---|---|---|
| Video Explainer | README; CLI guide; implementation/verification and engine parity docs; renderer manifests and schemas | Dedicated Superhead descriptor, universal orchestrator manifest, archive checksum, end-to-end test receipt |
| SKILL ANALYZER | README; engine architecture/method references; test files | Standard CLI/MCP contract, Superhead descriptor, orchestrator manifest, archive checksum |
| A.S.F.R.E.E | README; architecture, data contracts, governance references and tests; LICENSE | Orchestrator manifest, standardized CLI/MCP guide, archive checksum, host evidence |
| HSAR | README; 3E architecture/governance; analytics runtime docs/contracts; local runtime and test files | Orchestrator manifest, archive checksum, canonical Git source and live host invocation receipts |
| Plugin Agent Orchestrator | README; architecture/lifecycle references; test file; MCP-related skills | Explicit supported CLI/MCP interface contract and standard verification/checksum docs |
| PRE/RPEDS | README; architecture contract and test files | Standard Superhead descriptor, machine manifest, archive checksum and independent release attestation |

## Registry and distribution are separate

The 26-entry HSO catalog is not a claim that all packages are installable. The distribution registry retains `blocked`, `snapshot_only`, `candidate_incomplete`, `private_source_restricted`, `review_required` and `legacy_redirect` states. These remain authoritative until blockers are cleared with evidence.

A version discrepancy also exists for HSAR: Plugin Creator read-back reports **0.6.7**, while the HSO catalog snapshot still records **0.6.1**. This is version-registry drift requiring separate reconciliation.

## Two private packages observed outside the 26-entry catalog

| Package | Plugin Creator ID | Version | Current release | HSO status |
|---|---|---:|---|---|
| HSO REA Defense Orchestrator | `plugins_6b0d5d7addcc8191ad746776d2550e91` | 0.1.0 | `pluginrel_6b0d5d7ea950819181a93897bada6367` | Not present in the audited 26-entry HSO catalog; package documentation describes HSO PR #72 as a proposal. |
| Multifunctional Fullstack Developer Orchestrator | `plugins_6b0d6890c7648191a6e5c6dd3ea03c3c` | 0.1.0 | `pluginrel_6b0d6893f6708191a6e5c6dd3ea03c3c` | Not present in the audited 26-entry HSO catalog; README and 16 specialist skills exist, but Superhead/verification/CLI-MCP descriptor set is absent. |

**Correction required in REA docs:** the Plugin Creator identity and release do exist as listed above. HSO registration remains a separate proposal and must not be represented as live registration until the parent registry is reconciled and GOV-01 gates are met.

## Evidence limits

- Plugin Creator read-back supplied package metadata and file inventories. Exact archive bytes for each package were not available for this audit.
- Therefore no per-package archive SHA-256 is asserted. Descriptor records must use `PENDING_ARCHIVE_BYTES`.
- No package test suite was executed as part of the inventory audit.
- Private package source/instructions are not copied into the public HSO parent by this change.
- This audit is not evidence of host indexing, MCP invocation, production deployment, source/package parity, license clearance or distribution eligibility.

## Required follow-up

1. Reconcile REA and Fullstack identities into HSO proposal records without promoting them automatically.
2. Reconcile HSAR 0.6.7 against the HSO 0.6.1 catalog snapshot.
3. Have each child package owner add the standard descriptor artifacts to the canonical source/package.
4. Retrieve and freeze each exact release archive, calculate and verify its SHA-256, then bind the checksum to the release evidence.
5. Run package CI and named-host invocation tests; keep skipped/unavailable paths explicit.