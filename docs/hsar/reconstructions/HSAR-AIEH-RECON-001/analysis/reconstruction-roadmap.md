# HSAR-AIEH-RECON-001 — Reconstruction Roadmap

## Execution boundary

This work is registered on feature branch `hsar/aieh-recon-001-20261206` from HSO base `bab0665e817487f68274cb6dc93b15be6bef9440`. No changes are made to HSO `main`, HSMART, plugin packages, production services, credentials, autonomy policy or runtime activation. Merge, release, deployment, privileged permission change or runtime activation remain human/GOV-01 actions.

## Current gate results

| Gate | Result | Evidence / limitation |
|---|---|---|
| G1 — Immutable inventory and requested content extraction | PASS (scoped) | Exact commit pinned; recursive tree is not truncated; 2,015 entries inventoried; all 118 README, 56 manifests, 20 dependency files, 51 lockfiles, 88 config files, 43 script/tool paths and 49 notebooks fetched/read. Two notebooks are zero-byte. |
| G2 — Eight-candidate decomposition | PARTIAL | WP-1 static deep inspection completed for eight candidates. No candidate installed/executed; licensing closure, automated tests and dependency scans are not complete. |
| G3 — Duplicate and compatibility analysis | PARTIAL | High-level overlap against 28 HSO plugin identities and 15 compatibility edges recorded. Full semantic comparison against the HSAR skill corpus remains open. |
| G4 — Security and provenance review | PARTIAL | Baseline and WP-1 static findings plus license/provenance dossier recorded. Full secrets/SBOM/CVE/license scanning, dynamic tests and independent review remain NOT_RUN. |
| G5 — Candidate technical validation | NOT_RUN | No selected project installed or executed; no runtime, benchmark or host-invocation receipt exists. |

**Overall:** `ANALYZED_PARTIAL`. No capability from this source is marked VERIFIED.

## Decision rules

- Preserve the source snapshot and recoverable context.
- Reconstruct interfaces and behavioral patterns rather than importing a second orchestration/database/control plane.
- Keep HSMART database migration lineage and HSO ownership boundaries authoritative.
- Any candidate dependency needs version pins, license/provenance clearance, threat review, compatibility contract, negative tests, rollback and evidence before adoption.
- Keep candidates inactive until acceptance gates and GOV-01 authorization are satisfied.

## Work packages

### WP-0 — Registry, immutable source baseline and requested content extraction — COMPLETE (scoped)
- Register `patchy631/ai-engineering-hub` as a related external engineering reference, not a canonical plugin source.
- Pin exact source commit and retain recursive Git tree inventory.
- Fetch/read 118 README, 56 manifests, 20 dependency files, 51 lockfiles, 88 configuration files, 43 script/tool paths and all 49 notebook files (47 valid JSON, two zero-byte); record path, blob SHA and size in `inventory/source-content-extraction.json`.
- Reconcile README index discrepancy; retain source license/provenance gaps in `analysis/license-and-provenance.md`.
- Keep it out of `catalog/hsar-som-source-attestation-manifest.json`; no git submodule and no runtime dependency.

### WP-1 — Candidate deep inspection — STATIC PASS / execution NOT_RUN
- Eight priority candidates were inspected at source level for entrypoints, dependency graph, data flows, provider boundaries, approval/auth controls, destructive operations and test structure.
- Results are recorded in `analysis/WP-1-candidate-deep-inspection.md`.
- No candidate was installed, executed, benchmarked or host-activated. WP-1 does not imply technical acceptance.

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

Complete WP-2 semantic duplicate/ownership reconciliation against the full HSO plugin and HSAR skill corpus, using exact source path/blob evidence and current canonical owner records. Do not install frameworks, activate runtimes or mark candidate capabilities VERIFIED before security/provenance closure, negative tests and independent review.
