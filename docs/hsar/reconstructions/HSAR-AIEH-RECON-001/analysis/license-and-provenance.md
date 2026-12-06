
# AIEH License, Source and Dependency Provenance Review

**Work item:** HSAR-AIEH-RECON-001  
**Source pin:** patchy631/ai-engineering-hub@042aeb5067384981eeba6a07fa882f436bb1660d  
**Review class:** Static provenance and metadata review only  
**Disposition:** PARTIAL / rights review required for selected nested material

## Repository-level license evidence

| Scope | Observed file / metadata | Evidence | Interpretation |
|---|---|---|---|
| AIEH repository root | LICENSE | Blob 84ee68d33c9b68bae6c139f591996f021a02b23a | Root declares MIT. Preserve the license when using repository material, but do not assume every bundled third-party subtree is owned by the root author. |
| kitops nested ML project | kitops-mcp/ml-project/docs/LICENSE | Blob f49a4e16e68b128803cc2dcea614603632b04eac | Nested documentation declares Apache-2.0. Treat its scope separately from the root license. |
| Other nested roots | No additional explicit LICENSE/NOTICE/COPYING files found by the pinned recursive-tree search | Exact recursive tree, truncated=false | Absence from the tree is not proof of public-domain or MIT ownership. Need upstream attribution / rights confirmation where code or text is clearly imported. |

## Hugging Face skills subtree

Upstream huggingface/skills contains an Apache-2.0 root license. Its LICENSE exists in the upstream repository from initial commit 2a30f92beb97bd8815c9e516e1e7995d5fb9bd45 (2025-11-24). An upstream comparison point before the AIEH pin is 386571e3e65ef0c129af2747ff36d1fa6fc5b8a4 (2026-03-23); upstream LICENSE blob at that point is 261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64.

The AIEH subtree contains nine local SKILL.md definitions. Several correspond in topic and content to upstream Hugging Face skills, but paths have been renamed and skill text has been changed or extended. Two local skills (Bright Data Web MCP and Hugging Face Tool Builder) are not direct matches for the upstream counterparts checked. The AIEH subtree itself has no LICENSE or NOTICE; two frontmatters refer to LICENSE.txt, but no such file was found in the subtree.

Examples of pinned upstream counterparts:
- skills/huggingface-jobs/SKILL.md — blob 280ecc1bce7b67623b4edc6b0de5ecdbdae3d400
- skills/huggingface-llm-trainer/SKILL.md — blob aa74347d9739c66b371d172cb92f8cb22e9f0481
- skills/hf-cli/SKILL.md — blob 3604c4758671eba2b95b54746cbd961301d2491
- skills/huggingface-datasets/SKILL.md — blob 16ff9665c71bd7d7a3cd4e5eaa67078a41cad750
- skills/huggingface-community-evals/SKILL.md — blob a68b2e79958930b3913cb8e7667e07000031e40b
- skills/huggingface-paper-publisher/SKILL.md — blob 01b7db0cb9e30912eda8aa2b73a744c17ab1e176
- skills/huggingface-trackio/SKILL.md — blob 58ae095f3fe5eb75a523456f6a9f7cbd76e13a24

**Disposition:** upstream license provides meaningful provenance evidence for upstream-derived content, but local modifications, copied sections, unique skills, local absence of LICENSE/NOTICE, and exact attribution still need reconciliation before copying or redistributing. Reuse of general skill frontmatter / packaging pattern is separable from copying skill text and still requires evidence of origin. Do not package this subtree as canonical HSO skills yet.

## Open Agent Builder / Firecrawl provenance

AIEH README identifies open-agent-builder as a fork/derivative of firecrawl/open-agent-builder. At the reviewed upstream repository endpoint, GitHub repository license metadata was null and both LICENSE and NOTICE at upstream main root returned 404. No local LICENSE/NOTICE was found in the bundled AIEH subtree.

**Disposition:** keep the project at research-only status. Do not copy, fork, package or redistribute its source into HSO until upstream rights and the exact code lineage are resolved. AIEH root MIT cannot be used as a substitute for third-party source provenance.

## Dependency provenance and supply-chain signals

- Extracted all 56 project manifests, 20 dependency files and 51 lockfiles from the pinned AIEH tree.
- Selected lockfiles show materially distinct project environments rather than a shared runtime: build-code-harness pins 161 UV packages; context-engineering-workflow 199; rag-sql-router 192; open-agent-builder has 1,126 npm package entries.
- Python project constraints are heterogeneous: Build Code Harness >=3.11, Context Engineering Workflow >=3.13, RAG SQL Router >=3.12, and GroundX pipeline >=3.8.1.
- Reviewed UV lockfile sources were PyPI registry-based; no Git dependency source was identified in the inspected lockfiles. This is not a full vulnerability or license audit of every transitive package.
- Open Agent Builder package-lock license metadata contains multiple license families, including MIT, Apache-2.0, ISC, BSD-3-Clause and LGPL variants, with a small number of dependencies missing license metadata. Lock metadata is an inventory hint, not a substitute for each package's license text and terms.
- A tracked openai-swarm-ollama/.env file contains a literal fake-key placeholder rather than a credential proven live. It should still be treated as a secret-hygiene defect: keep .env ignored and publish only .env.example templates with empty placeholder values.

No package was installed, no dependency resolver/build was run, and no CVE/license scanner was executed as part of this static review.

## Required closure evidence

1. Trace each copied/derived nested project to a pinned upstream commit and record path-level provenance.
2. Preserve correct LICENSE/NOTICE attribution and add missing notices only when the source owner/license permits it.
3. Resolve rights for Firecrawl-derived Open Agent Builder source before any source reuse.
4. Inventory all direct and transitive dependency licenses from package metadata and authoritative license files; explicitly resolve unknown/missing and copyleft obligations.
5. Run pinned dependency security and license scans in an isolated environment only after a bounded candidate is selected.
6. Store scanner versions, exact lockfile hashes, command, full report digest, and independent review evidence.

**Current outcome:** source/license provenance is partially established. No source package is cleared for wholesale incorporation into HSO.
