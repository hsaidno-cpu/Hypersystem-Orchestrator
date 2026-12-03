# Logo Analyzer — Private Package Reference

**Registry identity:** `logo-analyzer`  
**Display name:** Logo Analyzer  
**Plugin Creator ID:** `plugins_6b10f92461e881919ec0336fb2a267a4`  
**Release:** `pluginrel_6b110156330c81918301a916a6c0ed16`  
**Version:** `0.1.1`  
**Scope / discoverability:** `USER / PRIVATE`  
**Verified package inventory:** 13 files, including seven `SKILL.md` files and three supporting references  
**0.1.1 update-overlay ZIP SHA-256:** `93c322fb35c72330ef49487d5eb74e378f605762388851339d3dfb48ba15ac9c`  
**0.1.1 update-overlay ZIP size:** 14508 bytes

## Canonical package

[Open Logo Analyzer in ChatGPT](https://chatgpt.com/plugins/plugins_6b10f92461e881919ec0336fb2a267a4)

Plugin Creator source/release read-back confirmed the package identity, version, current release, full file inventory, and all seven skill files. This is package-storage evidence only.

## Private package contents

The private package contains these skills:

1. `logo-forensic-analysis` — master audit and report orchestration.
2. `logo-visual-anatomy` — color, shape, type, composition, hierarchy, placement, whitespace, and reproduction.
3. `logo-semiotics` — denotation, connotation, signifier/signified, icon/index/symbol, audience readings, and cultural context.
4. `logo-geometry-golden-ratio` — geometry, grids, ratios, curves, symmetry, and falsifiable golden-ratio tests.
5. `logo-originality-screening` — traceable, bounded similarity/provenance screening.
6. `logo-strategic-fit` — weighted alignment against an explicit brand brief.
7. `logo-reverse-engineering-analysis` — component/layer decomposition, primitive/path hypotheses, construction graph, plausible build sequence, and a reproducible reconstruction specification.

Supporting references: `analysis-rubric.md`, `evidence-and-methodology.md`, and `report-template.md`.

## Source and redistribution boundary

A canonical child Git repository has not been identified. The public HSO parent stores this pointer and metadata only; private skill bodies and supporting references are not copied here. The package's redistribution/license status has not been independently cleared. Do not mirror, sublicense, or publish private package contents based on the parent repository's license.

## Runtime and acceptance boundary

- HSO routing is declarative under `plugin.logo_analysis`.
- Required action/capability: `plugin.skill.invoke.logo-analyzer`.
- That capability is intentionally absent from `catalog/hso-runtime-capabilities.json`.
- HSO must return `BLOCKED_CAPABILITY` until a verified host adapter, authentication/authorization scope, host indexing, exact-version invocation, and host-native receipt are available.
- No HSO host invocation, independent acceptance, or production readiness is claimed.

**Current disposition:** private package verified; HSO source parity, rights clearance, host indexing, live invocation, and independent acceptance remain open.
