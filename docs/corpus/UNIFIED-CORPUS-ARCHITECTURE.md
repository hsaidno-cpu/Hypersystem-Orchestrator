# HSMART-HSO Unified Logical Corpus Architecture

**Proposal:** HSO-CORPUS-ARCH-001  
**Revision:** 0.1.0  
**Snapshot:** 2026-12-06  
**State:** Draft architecture; production schema and deployment are held pending migration reconciliation and GOV-01 approval.

## Decision

Adopt one **Unified Logical Corpus** over **federated physical sources**. Reuse the existing HSO Universal Ecosystem Atlas as the cross-source resource identity and navigation layer. Do not create a second component registry or a competing terminology dictionary.

The corpus is a knowledge access layer, not a transfer of source ownership. Each domain retains its canonical source and lifecycle.

## Logical layers

| Layer | Canonical owner | Corpus responsibility |
|---|---|---|
| Source authority | GitHub repositories, SDGDS, approved Notion records, Supabase runtime metadata, approved external sources | Source identity, scope, revision, rights and authority |
| Resource identity | Atlas Resource Registry | Stable Atlas IDs, canonical URLs, aliases and source bindings |
| Domain knowledge | SDGDS and HSAR | Terms, components, capabilities, evidence, methods and domain relationships |
| Document corpus | HSO corpus store | Immutable normalized versions, chunks, source locators and search metadata |
| Knowledge graph | Atlas Relationship Registry | Typed relationships with evidence, confidence and validity |
| Retrieval | HSO Corpus API/MCP | ACL-filtered lexical, semantic and graph retrieval with citations |
| Governance | GOV-01 and PRE/HSO controls | Source allowlists, approvals, retention, access, change and closure evidence |

## Existing components to reuse

1. Atlas resources provide cross-source identity. A source identity remains the immutable `(source_key, external_id)` pair until explicitly reconciled to an Atlas resource.
2. Atlas relationships remain the typed evidence-bearing graph. Verified, inferred and unverified edges must remain distinct.
3. Atlas conversation captures remain structured, redaction-aware decision/correction records. They are not evidence of a passive global transcript collector.
4. SDGDS remains canonical at HSMART `docs/glossary/terms.json`; Notion is a browse/review projection.
5. HSAR Component Registry and Evidence/Change Ledgers remain domain projections attached to Atlas IDs. Do not clone entire records as a second registry.
6. Mission Control continues to own operational sync state, source status, audit and work-item functions. Corpus ingestion gets its own run/item ledger.

## Source authority rules

- HSMART code, contracts, migrations and tests: HSMART GitHub at exact commit/path/blob.
- HSO code, catalogs, routing, schemas and workflows: HSO GitHub at exact commit/path/blob.
- Terminology: SDGDS canonical GitHub registry.
- Component anatomy and forensic knowledge: accepted HSAR contracts/records with exact source references.
- Runtime/deployment state: live Supabase metadata and verified runtime receipts. Repository code does not prove deployment.
- Human decisions: approved governance records. Machine sync receipts do not equal human approval.
- Third-party content: canonical upstream source, only after allowlist and license review.

Conflicts remain visible. Do not silently select the newest timestamp when authority differs.

## Immutable identity and version rules

- Atlas Resource ID is the stable cross-source identity after reconciliation.
- Document version identity is content SHA-256 bound to an Atlas resource and source revision.
- New content creates a new immutable document version; it does not overwrite history.
- Chunk IDs are deterministic from document-version ID, ordinal and chunk digest.
- Exact content duplicates across different resources are duplicate candidates, never automatic merges. Preserve both provenance chains until identity reconciliation is approved.
- Search results must return document-version reference, source locator, digest and authority/evidence state. Similarity score is not proof of authority.

## Ingestion control loop

`discover -> authorize -> pin -> fetch -> redact/classify -> extract -> normalize -> hash -> resolve Atlas resource -> version -> chunk -> embed -> persist -> verify read-back -> update cursor`

A source is COMPLETE only when the declared scope has been fully paginated, each eligible record has an explicit outcome, persisted records pass read-back/hash verification, and the scope hash is recorded. Partial, skipped, restricted, failed and not-attempted remain separate states. No absence-based deletion is permitted from a partial scan.

## Retrieval modes

- **Lexical:** PostgreSQL full-text search over chunks and selected metadata.
- **Semantic:** pgvector similarity pinned to an approved model, revision and dimensions.
- **Hybrid:** reciprocal-rank fusion of lexical and semantic candidates.
- **Graph expansion:** traverse approved Atlas relationships after primary retrieval, retaining edge evidence and confidence.
- **Evidence lookup:** exact source revision, blob/path, digest, extractor version and observation time.

Modes may be unavailable independently. Lexical-only retrieval must not be described as semantic retrieval.

## Security and governance invariants

- Default deny. Internal material requires authenticated active HSO membership and the required scope/classification.
- Never expose Supabase service-role credentials to browsers, agents or MCP clients.
- Keep RLS enabled on exposed corpus tables. Retrieval must use caller identity and preserve RLS; no casual SECURITY DEFINER bypass.
- Source allowlists, private-repository authorization, license checks, redaction and classification precede extraction/embedding.
- Secrets and restricted instructions are never copied into corpus content. Raw transcripts require explicit authorization.
- Human approval, technical verification, runtime execution and deployment remain separate states.
- Corpus changes cannot approve merges, releases, credentials, deployments or autonomy increases.

## Migration and delivery order

1. Reconcile live Supabase migration history and restore canonical Atlas migration/function sources to HSO GitHub.
2. Freeze physical schema and access policy as a reviewed migration proposal.
3. Test ingestion against fixtures and local durable staging.
4. Apply schema only to isolated development after migration lineage is coherent.
5. Pilot an approved source set; verify counts, digests, cursors, idempotency and access denial.
6. Benchmark lexical retrieval first. Enable embeddings only after an embedding model is pinned.
7. Obtain independent review and exact GOV-01 approval before controlled promotion.

## Acceptance gates

| Gate | Required evidence |
|---|---|
| G1 Source authority | Allowlist, owner, license, exact revision, locator and digest |
| G2 Extraction | Parsed/ignored/restricted/error counts and deterministic extraction |
| G3 Persistence | Immutable versions/chunks, idempotency, transaction and read-back digest |
| G4 Identity/graph | Atlas resolution, duplicate candidates and typed edge evidence |
| G5 Retrieval | Lexical/vector/hybrid evaluation with held-out queries and citations |
| G6 Security | RLS, active-member, role/scope denial, secret-scan and redaction tests |
| G7 Operations | Pagination-complete sync, retries, checkpoints, freshness, replay and recovery |
| G8 Governance | Exact PR/head, CI evidence, approval binding and verified deployment/read-back |

No overall PASS is allowed while any mandatory gate is blocked or unassessed.
