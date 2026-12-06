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

The baseline dossier records 12 static security findings in `analysis/security-findings.md`. WP-1 adds candidate-specific deep inspection and 15 conversion items (some re-analyse the baseline findings rather than representing 15 wholly new vulnerabilities). High-priority issues include:
- Milvus collection drop and Zep thread deletion during context-engineering-workflow initialization.
- Open Agent Builder resume defaulting to approved when payload is missing; approval actor/owner binding and durable state are not demonstrated; resolved records are removed after 24 hours.
- Build Code Harness uses terminal input() rather than scoped GOV-01/HACP approval and interpolates a model-controlled test path into a shell command.
- RAG SQL Router exposes a free-form SQL text area to the demo database query path without a visible SQL policy boundary.
- GroundX pipeline sends documents to a hosted parser, leaves temp-file cleanup unproven, and clears a named Opik dataset during evaluation.
- Hugging Face extension contains an rm -rf link-rebuild step and a GGUF conversion script that installs packages and builds external source without an immutable upstream pin.
- A tracked .env file contains a fake-key placeholder; no live credential was confirmed.

Full source/license provenance is recorded in `analysis/license-and-provenance.md`. Findings are static observations; no exploit demonstration, dynamic tests, dependency CVE scan, SBOM, container scan or host activation was performed.## 7. Acceptance gates

| Gate | State | Evidence / limitation |
|---|---|---|
| G1 — immutable inventory and requested content extraction | **PASS (scoped)** | Exact pinned tree is complete; 118 README, 56 manifest, 20 dependency, 51 lockfile, 88 config, 43 script/tool path and 49 notebook files were fetched/read. Two notebooks are zero-byte; remaining non-text assets are indexed by SHA/size. |
| G2 — eight-candidate decomposition | **PARTIAL** | WP-1 source-level inspection completed for eight priority candidates; no candidate installed or executed; project-level dependency/licensing and test validation still need additional evidence. |
| G3 — capability ownership/semantic reconciliation | **PARTIAL** | High-level mapping to 28 HSO plugin identities and 15 compatibility edges exists; semantic comparison against the full HSAR skill corpus remains open. |
| G4 — security and provenance review | **PARTIAL** | Baseline static findings plus WP-1 candidate findings and license/provenance dossier exist; full scanner suite, dependency CVE scan, license scanner, dynamic test and independent review remain NOT_RUN. |
| G5 — runtime and benchmark verification | **NOT_RUN** | No candidate was installed or executed; no reproducible runtime benchmark, host activation or invocation receipt exists. |

**Overall:** `ANALYZED_PARTIAL`. No capability from this repository is marked VERIFIED, PERFORMANCE_VALIDATED or host-accepted.## 8. Evidence artefacts and next work

- [Complete source-content extraction inventory](inventory/source-content-extraction.json) — all requested file classes, source blob SHAs, counts, notebook validity and provenance references.
- [WP-1 candidate deep inspection](analysis/WP-1-candidate-deep-inspection.md) — eight-candidate entrypoints, dependency/data flow, risks, test status, and conversion decisions.
- [License and provenance review](analysis/license-and-provenance.md) — root/nested license evidence and external upstream rights boundaries.
- [Full recursive tree inventory](inventory/full-inventory.json), [capability reconciliation](analysis/capability-reconciliation.json), [baseline security findings](analysis/security-findings.md), and [reconstruction roadmap](analysis/reconstruction-roadmap.md).

WP-0 requested content extraction is complete at the pinned source commit for the specified classes. WP-1 deep inspection is complete at a static/source-review level for the eight priority candidates. Next work is WP-2 semantic duplicate/ownership reconciliation against the full HSAR/HSO plugin and skill corpus; then WP-3 isolated security/license scans and negative-test design; only then may bounded WP-4 reconstruction pilots be proposed. GOV-01 approval is required before merge or privileged/runtime adoption.

**NO PROCESS WITHOUT RECORD. NO PROGRESS WITHOUT EVIDENCE. NO CHANGE WITHOUT HISTORY. NO CLOSURE WITHOUT AUDIT.**
