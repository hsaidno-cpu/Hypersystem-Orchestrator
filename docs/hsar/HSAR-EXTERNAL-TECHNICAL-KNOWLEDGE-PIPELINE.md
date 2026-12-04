# HSAR External Technical Knowledge Intelligence Pipeline

**Status:** Additive HSO implementation proposal; pilot source pinned; execution remains disabled.
**Source ID:** `HSAR-EXTSRC-TBSK-001`
**Pilot:** trimstray/the-book-of-secret-knowledge

## 1. Purpose and boundary

The pipeline converts a pinned external technical reference catalog into structured, provenance-bound, quality-profiled knowledge that HSAR can analyze and HSO can govern. It is not a plugin installer, package manager, shell runner, vulnerability scanner, or authority to execute referenced tools.

- HSO owns source manifest, ingestion code, contracts, validations, tests and evidence artifacts.
- HSAR consumes the resulting knowledge records and relates them to its component/capability graph.
- HSMART remains a separate platform and may consume results only through an accepted consumer contract.
- SDGDS remains the canonical terminology authority.
- PRE/RPEDS retains decision lineage and evidence references where the integration contract is accepted.

This change does not modify the private HSAR source repository, install HSAR, provision credentials, update HSMART, change routing, or deploy runtime services.

## 2. Pinned pilot source

- Canonical repository: `trimstray/the-book-of-secret-knowledge`
- Commit: `7d37069a361d3fd9f214480755f7969744e866fa`
- Commit tree: `129c951187ab46ea1cb76b50f958a08888ef0eba`
- README Git blob: `2c1b9e4ee145961275b20df550d190446a65e579`
- LICENSE Git blob: `bd287cff5902694d9837406f6c81d70a9731084f`
- Repository license identifier: MIT
- Upstream commit signature: unverified/unsigned at the pinned commit.

The original branch has not received a push since November 2024. A 2026 community PR reports that the original maintainer is no longer maintaining it; the pipeline records this as a community-reported maintenance risk, not an owner-issued declaration.

The repository MIT license applies to its own material subject to notice requirements. It does not establish the license or redistribution rights of every linked third-party project. Every resource therefore starts with `RESOURCE_LICENSE_UNKNOWN`.

## 3. Acceptance gates

| Gate | Implementation | Evidence boundary |
|---|---|---|
| G1 Source Integrity | Verify canonical repository identity, immutable commit, tree SHA, complete tree, README/LICENSE Git blob SHAs, SPDX metadata and content digests | Proves the pinned snapshot, not that the commit is signed or that a tool works |
| G2 Extraction | Parse all 15 categories, linked resources, shell tool references, recipes, procedures and functions; attach source line references | Proves extraction from pinned README; command bodies are not copied into records |
| G3 Data Quality | Detect duplicate URLs, missing metadata, source age, upstream freshness and link states | HEAD checks are optional; 401/403/429/5xx and redirects are not silently labelled dead |
| G4 Technical Validation | Read current GitHub metadata for ten priority candidates: canonical identity, node ID, branch, archived state, last push and license | Metadata verification is not functional testing, security audit or proof of safety |
| G5 Capability Mapping | Map resource categories/keywords to proposed HSO plugin relationships and capability domains | Candidate taxonomy only; no invocation/performance claim |
| G6 Governance | Validate a separate execution registry with default DENY; pilot rejects all non-empty entries | The pipeline cannot admit, enable, install or execute resources |
| G7 Evidence | Generate ingestion receipt, validation receipt, resource snapshot and per-run hash-chained audit events | SHA-256 and local hash chain provide content-integrity evidence only; not HMAC, WORM or independent attestation |

## 4. Resource record model

Each record contains a stable snapshot-local ID, source ID, type, title, canonical/normalized URL, category/subcategory, exact source commit/path/line, trust state, technical-validation state, rights state, security-review state and execution blockers.

- `UNVERIFIED_EXTERNAL_REFERENCE`: discovered in an external source.
- `UPSTREAM_METADATA_VERIFIED`: only upstream repository identity/metadata was checked.
- `VERIFIED`: reserved for separately defined technical validation with evidence and an objective oracle.
- `RESOURCE_LICENSE_UNKNOWN`: third-party rights are not yet assessed.
- `DENIED`: current execution eligibility for every pilot resource.

Shell recipes are catalogued by heading, related tool, code-block count/language and source line. Raw command bodies are not included in the pilot dataset and are never run.

## 5. Capability mapping

The mapping catalog relates candidate resources to existing HSO identities such as HSAR, SKILL ANALYZER, A.S.F.R.E.E, Evaluator Team, Skill Developer Orchestrator, Workflow Systems Orchestrator, CommandCraft 56, Agent Skills Atlas and ESRO.

These relationships help identify which HSO specialist may analyze/evaluate a resource, whether an overlapping capability already exists, and what integration evidence would be needed. A mapping is not proof that a plugin is installed, invoked, connected to a resource or capable at runtime.

## 6. Execution admission

The execution registry starts empty by design. This pilot rejects any non-empty registry. Future admissions require a separate governed change binding the exact resource and source digest, technical verification, resource-specific rights clearance, security review, real runtime test, action/permission contract, scoped human approval and audit receipt.

The pipeline has no promotion command and cannot create approvals. This preserves the existing HSO default-deny policy and GOV-01 authority boundary.

The implementation reuses HSO's existing read-only `GitHubAPI`, `hsar_som_assurance` role-scoped HMAC functions and `AuditLog` implementation. It does not introduce a second GitHub client or a second persistent audit-log format. `--audit-log` is optional and appends through `tools.hso_super_orchestrator.AuditLog`; without that path, only the per-run evidence export is written.

## 7. Run the pipeline

Fixture-only parser/test run:

~~~~bash
python tools/hsar_external_knowledge_pipeline.py --readme tests/fixtures/tbsk-readme-fixture.md --out ./build/hsar-external-knowledge-fixture
~~~~

Exact pinned source ingestion:

~~~~bash
python tools/hsar_external_knowledge_pipeline.py --live --verify-priority --out ./build/hsar-external-knowledge
~~~~

Optional best-effort link checks:

~~~~bash
python tools/hsar_external_knowledge_pipeline.py --live --verify-priority --check-links --link-limit 1200 --out ./build/hsar-external-knowledge
~~~~

Link checks issue HEAD requests only, resolve and reject non-public IPs before connecting, and do not retry with GET. Some websites reject HEAD or rate-limit scanners; those outcomes remain distinct from 404/410. Run broad checks only in a controlled egress environment.

- `GITHUB_TOKEN` is optional for public GitHub metadata but recommended to avoid low anonymous API quota.
- No write token or signing secret is required.
- Never put secrets in the manifest, resource snapshot or evidence artifacts.

Generated artifacts: `resource-snapshot.json`, `ingestion-receipt.json`, `validation-receipt.json`, `audit-chain.json`.

## 8. Freshness and quality interpretation

A snapshot can be pinned and reproducible while stale. The old parent-list push date is surfaced as a source freshness warning. Resource-level freshness is derived from each upstream repository; it is not inferred from the date of the parent catalog.

Duplicates are preserved with duplicate-group references rather than silently removed. Missing descriptions are reported but do not invalidate procedures whose titles and code metadata provide the procedure identity. A 403 is not a dead link; an unavailable or rate-limited service is not necessarily permanently gone.

Stars are recorded only as an adoption signal, never as trust or quality scores.

## 9. Acceptance and current claims

- G1: exact pins were checked during pilot preparation; the live workflow re-verifies them. Commit signature is unsigned/unverified.
- G2: extractor is designed for all 15 categories; full live extraction must be evidenced by the manual workflow before declaring a complete live run.
- G3: static duplicate/missingness profiling is implemented; link and upstream checks are separate evidence.
- G4: metadata validation is implemented for ten priority candidates; functional/security validation is not claimed.
- G5: candidate relationships are schema-checked against current plugin IDs; invocation is not claimed.
- G6: default-deny registry and fail-closed non-empty-registry rejection are implemented.
- G7: receipts and hash-chain verification are implemented. HMAC signing uses `HSAR_EVIDENCE_HMAC_KEYS_JSON` with the existing `hsar-source-collector` role key when available; otherwise receipts are unsigned and marked `CONTENT_INTEGRITY_ONLY`. Shared HSO AuditLog append requires an explicit `--audit-log` path. WORM retention is not implemented.

A CI pass proves contract/tests in the HSO branch. It does not prove live ingestion, tool functionality, host invocation or production deployment.

## 10. Recovery

- Source identity/tree/commit/blob mismatch: stop; do not fall back to the moving branch.
- API rate limit/transient failure: preserve previous verified evidence and retry in a separate bounded run.
- Truncated tree: fail closed.
- Category parse gap: report coverage and block a full-coverage claim.
- Link check failure: classify temporary/restricted/blocked/dead; never delete a resource automatically.
- Invalid plugin mapping: reject unknown plugin keys.
- Non-empty execution registry: fail closed.
- Audit-chain mismatch: reject the evidence set.

No source repository is modified by this pipeline.
