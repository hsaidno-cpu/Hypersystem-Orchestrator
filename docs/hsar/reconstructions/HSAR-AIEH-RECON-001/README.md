# HSAR-AIEH-RECON-001
## AI Engineering Hub Capability Harvesting & Reconstruction

**Overall status:** `ANALYZED_PARTIAL`  
**Source status:** `IDENTIFIED; PINNED_FOR_STATIC_REVIEW`  
**Source repository:** [patchy631/ai-engineering-hub](https://github.com/patchy631/ai-engineering-hub)  
**Pinned branch/commit:** `main` / `042aeb5067384981eeba6a07fa882f436bb1660d`  
**Commit date/message:** 2026-10-30 / `Add multi-agent omnigraph demo`  
**HSO base:** `bab0665e817487f68274cb6dc93b15be6bef9440`  
**HSMART base:** `26bf979401499b503fc33f1dbe3247f495ad5659`  
**Working branch:** `hsar/aieh-recon-001-20261206`

## 1. Executive decision

AI Engineering Hub is a valuable external engineering reference collection, but it is not one platform or a canonical plugin package. The correct HSO disposition is **RELATED_PLATFORM / related_not_submodule**: record and pin the upstream snapshot, decompose its projects, and selectively reconstruct proven patterns. Do not add the collection to the plugin catalog, canonical source-attestation manifest, HSO runtime or HSMART execution plane.

The collection provides strong reference value for workflow authoring, engineering harness patterns, skill packaging, RAG/context engineering, document intelligence and evaluation. Static review found destructive data lifecycle behavior, unsafe `eval()`, approval fail-open paths, non-durable checkpointing and short-lived approval records. These defects make direct adoption incompatible with HSMART/HSO governance.

## 2. Immutable inventory snapshot

| Measure | Observed at pinned commit |
|---|---:|
| Recursive Git tree entries | 2,015 |
| Blob files | 1,519 |
| Tree directories | 496 |
| Root entries | 121 |
| Root directories | 117 |
| Root files | 4 |
| Root project README files | 107 |
| `pyproject.toml` files at project roots | 47 |
| `package.json` files at project roots | 5 |
| Requirements files at project roots | 11 |
| Jupyter notebooks | 49 |
| `SKILL.md` definitions | 10 |
| Environment files/templates | 54 |
| Total blob payload size from tree metadata | 377,349,830 bytes |

All 2,015 tree entries, paths, Git object SHAs and blob sizes are recorded in `inventory/full-inventory.json`. The inventory endpoint reports `truncated=false`.

### README count reconciliation

README claims Beginner 22, Intermediate 48 and Advanced 23 (93 total). Actual unique project links at this pinned README are Beginner 22, Intermediate 44 and Advanced 22 (88 unique links). Two links (`attention-is-all-you-need-impl`, `nvidia-demo`) do not resolve to a root directory at this commit. Therefore 86 linked project directories exist. Another 31 root directories are not listed in the README index. The discrepancy is retained, not silently repaired.

## 3. Source and provenance

- Root `LICENSE` is MIT (blob `84ee68d33c9b68bae6c139f591996f021a02b23a`).
- Two license-like files were found: root `LICENSE` and `kitops-mcp/ml-project/docs/LICENSE`.
- `open-agent-builder/README.md` identifies that subtree as a fork of [firecrawl/open-agent-builder](https://github.com/firecrawl/open-agent-builder); no nested LICENSE was found in the fork subtree or inspected upstream root.
- `hugging-face-skills/README.md` identifies it as an extension of [huggingface/skills](https://github.com/huggingface/skills), whose upstream LICENSE is Apache-2.0; no nested LICENSE/NOTICE was found in the extension subtree.
- Do not infer the root MIT file grants rights to every upstream-derived fragment, asset, model or dataset. Selected extraction requires component-level provenance and attribution review.
- The repository root has no GitHub Actions workflow directory; four workflow files exist under `hugging-face-skills/.github/workflows/`. No workflow run was returned for the exact pinned commit.
- The repository contains 377 MB of Git blob payload according to tree metadata, including notebooks, PDFs, video and audio. Do not ingest all binaries into HSO by default.

## 4. HSO/HSMART reconciliation

At HSO `bab0665e817487f68274cb6dc93b15be6bef9440`, the snapshots show 28 plugin identities, 15 compatibility edges, one engineering component (HSO Obsidian Knowledge Bridge, acceptance PARTIAL/runtime NOT_CONNECTED), and four runtime capability records. The runtime snapshot includes built-in sandbox/hash functions, a test-only fault injector and one read-only remote MCP Skill Analyzer capability. HSMART remains a separate repository and source of authority.

The priority candidates overlap with existing owners:
- Workflow builder patterns overlap AI Workflow Systems Orchestrator, Plugin Agent Orchestrator, HSO workflow planner and HACP.
- Coding harness patterns overlap Skill Developer Orchestrator, Skill Analyzer, Evaluator Team, A.S.F.R.E.E and HACP.
- Skill packaging overlaps Agent Skills Atlas, Skill Analyzer, SDO and HSAR.
- RAG/document processing overlaps SDGDS, HSAR and Universal Ecosystem Atlas.
- Evaluation overlaps Evaluator Team and PRE/RPEDS.
- MCP projects overlap the existing HSO MCP registry and remote MCP adapter.

**Ownership rule:** HSO remains the orchestrator and HACP the authorization/execution control plane. External projects may contribute adapters, schemas, UX patterns and evaluation methods, not competing control planes or canonical data stores.

## 5. Eight priority candidates

| Candidate | Strategic value | Disposition | Main blocker |
|---|---|---|---|
| `open-agent-builder` | Visual DAG authoring, node/edge model, streaming execution | Reconstruct UI/schema patterns | Approval fail-open, auth/audit gaps, in-memory checkpoint, unclear fork licensing |
| `build-code-harness` | Explore-plan-edit-test loop, sandbox and reviewer checkpoints | Reconstruct behind HACP | Terminal approval and E2B/provider dependency |
| `hugging-face-skills` | Skill frontmatter, packaging and deterministic registry validation | Integrate validation patterns | HF-specific scope and attribution requirements |
| `context-engineering-workflow` | Parallel RAG/memory/web/research context and relevance filtering | Reconstruct adapters | Destructive collection/thread lifecycle, Python >=3.13, SaaS dependencies |
| `eval-and-observability` | RAG traces and experiment evaluation | Pilot methodology only | Notebook sample; no run evidence |
| `trustworthy-rag` | Confidence-aware response evaluation | Reconstruct uncertainty/QA pattern | Confidence is not ground truth; hosted services |
| `rag-sql-router` | Hybrid relational/vector retrieval | Reconstruct policy-bound router | SQL authorization/parameterization and hosted validation need proof |
| `groundX-doc-pipeline` | Complex document extraction and structured pipeline | Benchmark parser adapter | Hosted GroundX dependency and data residency review |

Detailed mappings and additional references are in `analysis/capability-reconciliation.json`.

## 6. Security and reliability

Twelve static findings are recorded in `analysis/security-findings.md`. Highest-risk issues include:
- Milvus collection drop on initialization (`retriever.py:10-13`).
- Zep thread deletion on initialization (`memory.py:28-30`).
- `eval()` of LLM output and user input (`planning.py:41`, `tools.py:34`).
- Resume endpoints defaulting to approved when a resume payload is absent (`resume/route.ts:135`; `langgraph.ts:994`).
- Approval mutations lacking caller identity/ownership validation and cleanup deleting resolved records after 24 hours.
- Per-instance `MemorySaver` plus approval persistence TODO; not proven durable.
- Open Agent Builder declares test/script commands for paths absent from its pinned tree.

No dynamic exploit tests, dependency CVE scan, secret scan, SBOM, container scan or host activation was performed. Findings are static, path/line-specific observations.

## 7. Acceptance gates

| Gate | State |
|---|---|
| G1 — complete reproducible source tree inventory | **PASS (Git tree metadata)** |
| G2 — ownership/dependencies | **PARTIAL** |
| G3 — semantic duplicate/compatibility | **PARTIAL** |
| G4 — critical security findings/remediation paths | **PARTIAL** |
| G5 — selected candidate technical validation | **NOT_RUN** |

**No capability from this repository is marked VERIFIED.** No code was installed, imported, deployed or activated. This branch prepares an auditable proposal only; HSO `main` and HSMART `main` remain unchanged.

## 8. Next work

Follow `analysis/reconstruction-roadmap.md`: complete project-level README and dependency extraction, reconcile all selected capabilities against the full HSO plugin/skill baseline, execute static security and dependency tooling in isolation, then build bounded adapter prototypes and reproducible benchmarks. GOV-01 approval is required before merge or privileged/runtime adoption.

**NO PROCESS WITHOUT RECORD. NO PROGRESS WITHOUT EVIDENCE. NO CHANGE WITHOUT HISTORY. NO CLOSURE WITHOUT AUDIT.**
