# Unified Corpus Build Status

**Snapshot:** 2026-12-06  
**State:** architecture and local pilot prepared; NOT production deployed.

## Verified locally
- Deterministic normalizer/chunker and SQLite durable pilot store implemented.
- 10/10 unit tests passed.
- JSON schemas and GitHub Actions YAML parse.
- Retrieval handler validates caller JWT and active HSO membership; no service-role reference.
- Duplicate content across different resources is surfaced as a candidate, not auto-merged.
- Local lexical retrieval returns source provenance and defaults to public classification.

## Not claimed
- No GitHub, Notion or Supabase live ingestion adapter was executed by this pilot.
- No production Supabase DDL, extension installation, bucket, RLS policy, credential or secret was changed.
- No Edge Function was deployed; retrieval handler is staged source and fails closed until the search RPC exists.
- No embedding model/dimension is approved; semantic/hybrid modes are disabled.
- No MCP server was published or host-invocation tested.
- No production ingestion completeness or overall corpus PASS is claimed.

## Blocking prerequisite
Reconcile live Supabase migration history with checked-in HSO migrations and restore the exact source for the deployed Atlas reconciliation function before applying corpus migrations.

## Next gates
1. Restore and verify Atlas/migration-watchdog migration and deployed Edge Function sources.
2. Reconcile schema/migration history and produce a no-op drift receipt.
3. Complete read-only GitHub, Notion and Supabase source adapters and allowlists.
4. Apply DDL only in isolated development after exact GOV-01 authorization.
5. Pilot persistence and verify rows, digests, cursors, idempotency and RLS denial.
6. Benchmark lexical retrieval; pin embeddings only after evaluating the chosen model.
7. Independent review and exact approval before any production promotion.
