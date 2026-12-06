# HSAR-AIEH-RECON-001 — Reconstruction Roadmap

## Execution boundary

This work is registered on feature branch `hsar/aieh-recon-001-20261206` from HSO base `bab0665e817487f68274cb6dc93b15be6bef9440`. No changes are made to HSO `main`, HSMART, plugin packages, production services, credentials, autonomy policy or runtime activation. Merge, release, deployment, privileged permission change or runtime activation remain human/GOV-01 actions.

## Current gate results

| Gate | Result | Evidence / limitation |
|---|---|---|
| G1 — Source inventory reproducible | PASS (tree metadata) | Exact commit pinned; recursive tree not truncated; all 2,015 entries, paths, Git blob SHAs and sizes recorded. |
| G2 — Ownership and dependencies | PARTIAL | 117 root directories inventoried; eight priority candidates decomposed; dependency and service-provider extraction for selected candidates. Remaining projects need README/manifest/dependency review. |
| G3 — Duplicate and compatibility analysis | PARTIAL | Compared priority capabilities against HSO's 28-plugin catalogue, 15 compatibility edges, one engineering component and runtime registry. Full instruction-by-instruction semantic reconciliation remains open. |
| G4 — Critical security findings and remediation | PARTIAL | Twelve static findings and remediation paths recorded. No full-repository secrets/dependency/SBOM/container scan or dynamic security test executed. |
| G5 — Candidate technical validation | NOT_RUN | No selected project installed or executed; no runtime, benchmark or host-invocation receipt exists. |

**Overall:** `ANALYZED_PARTIAL`. No capability from this source is marked VERIFIED.

## Decision rules

- Preserve the source snapshot and recoverable context.
- Reconstruct interfaces and behavioral patterns rather than importing a second orchestration/database/control plane.
- Keep HSMART database migration lineage and HSO ownership boundaries authoritative.
- Any candidate dependency needs version pins, license/provenance clearance, threat review, compatibility contract, negative tests, rollback and evidence before adoption.
- Keep candidates inactive until acceptance gates and GOV-01 authorization are satisfied.

## Work packages

### WP-0 — Registry and immutable source baseline
- Register `patchy631/ai-engineering-hub` as a related external engineering reference, not a canonical plugin source.
- Retain exact commit, branch, root MIT license reference and recursive Git tree inventory.
- Keep it out of `catalog/hsar-som-source-attestation-manifest.json`: that manifest targets canonical child plugin packages with package identity/manifest/skill roots.
- No git submodule and no runtime dependency.

### WP-1 — Complete project-level extraction
- Read all project-root READMEs and manifests/lockfiles.
- Extract service providers, API-key requirements, model/data downloads, local/hosted runtime assumptions and licensing references.
- Record README link discrepancies and unindexed source projects without altering upstream facts.

### WP-2 — HSAR semantic reconciliation
- Compare candidate project capabilities against all 28 plugin identities and their skill instructions.
- Add source-to-capability mappings with evidence, ownership, dependency edges and duplicate/conflict confidence.
- Distinguish framework demonstrations from independent capability identities.
- Record ACP, A2A and MCP separately.

### WP-3 — Security remediation design
- Remediate SEC-AIEH-001 through SEC-AIEH-012 in isolated forks or reconstructed adapters.
- Build negative tests for destructive initialization, unsafe evaluation, missing/expired approvals, actor spoofing, checkpoint restart and graph validation.
- Generate SBOM, dependency report, secret scan, static-analysis and container evidence for selected code.

### WP-4 — Selective reconstruction pilots
1. **Open Agent Builder:** extract node/edge schema, visual authoring concepts and execution event contract; reimplement under HSO ownership and durable HACP persistence.
2. **Build Code Harness:** map explore-plan-change-test to HACP action lifecycle; use HACP-controlled sandbox and evidence capture.
3. **Hugging Face Skills:** port metadata parsing, generated registry views and manifest parity validation into HSAR contracts.
4. **Context Engineering Workflow:** define source adapters and relevance-evaluation contract; use existing canonical stores and provider-neutral interfaces.
5. **Evaluation/Trustworthy RAG:** establish datasets, rubrics, trace schemas and independent evaluator receipts.
6. **RAG SQL Router:** implement least-privilege SQL/vector routing with parameterized queries and access policy.
7. **GroundX Pipeline:** benchmark structured parsing against approved parser adapters on a fixed corpus.

### WP-5 — Benchmark and acceptance
- Measure quality, recall/precision, citation faithfulness, schema fidelity, latency, throughput, failure recovery, cost and resource usage.
- Compare against HSO/HSMART baseline using identical corpus, models, settings and hardware.
- Repeat benchmarks, retain raw outputs and hashes, and require independent reviewer assessment.
- Only then mark selected candidates `TECHNICAL_DONE` or `READY_FOR_GOV01`; GOV-01 explicitly decides approval/merge/activation.

## Immediate next action

Complete project-level README and dependency extraction, then run semantic duplicate detection against the full HSO plugin/skill baseline. Do not start framework installation or runtime activation before the security findings and ownership overlaps are reconciled.
