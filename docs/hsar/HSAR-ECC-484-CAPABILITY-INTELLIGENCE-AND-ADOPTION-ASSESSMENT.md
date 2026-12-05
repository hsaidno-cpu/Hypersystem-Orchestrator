# HSAR ECC 484-Capability Intelligence & Adoption Assessment

## Executive status

This intake is designed around **Unlimited Discovery, Governed Activation**. The catalogue retains every source capability as a future option. Adoption and runtime activation are separate decisions. A deferred or rejected adoption target must not remove its source capability from the knowledge inventory.

The source set is pinned to `affaan-m/ECC` commit `4adeee6732a12d1540f49a4d50a38ce8c97f9a53`, tree `d5f5b0b85a365444c6aa33d257af13a7dd89135b`. It contains 484 remaining capability identities after the 15 previously deep-reviewed records, from a 499-entry canonical catalogue.

The shard layout is 49 files: batches 001–048 are expected to contain 10 records each; batch 049 is expected to contain four. **This document does not declare the 484-record intake complete by assertion.** The machine reconciliation status remains `PENDING_MACHINE_RECONCILIATION` until the validator confirms all shards, row counts, uniqueness, source identity, and activation controls.

## Extraction and analysis contract

1. **Metadata/frontmatter:** Preserve each capability's raw frontmatter and a best-effort parsed field map. The raw block is authoritative where nested YAML, lists, folded blocks or quoting exceed the lightweight parser.
2. **Dependencies:** Capture in-source path references, unresolved path mentions, quoted capability slug references, external URLs, test/script candidates and requirement/evidence lines. This is static reference reconstruction, not a complete import graph or observed runtime call graph.
3. **Semantic duplicates:** Use lexical Jaccard similarity against HSO's 28-plugin responsibility catalogue as a screening layer. It identifies likely neighbours; it does not prove equivalence. High similarity can be false positive; low similarity can hide conceptual duplicates.
4. **Ownership/overlap:** Store ranked HSO owner candidates. The target owner must be manually adjudicated against the plugin's actual contract, negative triggers, authority, and lifecycle boundary.
5. **Host compatibility:** Compare source integration surfaces with the five HSO platform-registry targets. An adapter file, install script, prompt format, MCP configuration or host-specific syntax is not evidence that HSO can invoke it successfully.
6. **Benchmarking:** Current per-record scores are static structural triage only. They must not be presented as measured capability quality, correctness, latency, cost, reliability, safety or productivity. Behavioral benchmarks require pinned tasks, baseline/control candidates, repeatable sandbox runs and evaluator evidence.
7. **Adoption:** Unproven candidates remain `DEFER`; the source remains `RETAINED_OPEN_WORLD`; activation remains `DENY_BY_DEFAULT`. A targeted `ADD`, `ADAPT`, `MERGE` or `REJECT` decision requires evidence and GOV-01 approval. `REJECT` applies to the adoption target, never to catalogue retention.

## Current known limits

- Host invocation tests are `NOT_RUN`.
- ECC tests are inventoried by presence/path matching only; no full ECC test suite result is claimed.
- HSO runtime behavior is not changed or benchmarked.
- No sandbox behavior benchmark is claimed.
- License review must be item-level where source origin or third-party material differs; the root MIT declaration is not blanket clearance for every embedded asset.
- Regex security markers are triage signals, not a complete security audit.
- The static frontmatter parser is best-effort; consumers must retain/use the raw frontmatter field.

## Governance boundary

This intake does not change HSO runtime, policy, credentials, auto-adoption, the `main` branch, or deployment. The branch is an evidence/catalogue staging area only. No PR is created as part of this intake, avoiding accidental preview/deployment side effects.

## Machine validation

From the HSO repository root, run:

```bash
python tools/validate_hsar_ecc_full_inventory.py --root .
```

A valid completion requires exactly 49 shards and 484 unique records, the per-shard row counts in the manifest, source commit/path/blob identity for every record, and deny-by-default activation. Any missing shard, duplicate ID, malformed JSON, missing source identity, changed SHA or activation grant fails the audit.

## Completion gate interpretation

| Gate | What can be evidenced by this intake | State |
|---|---|---|
| Source pin | Repository, commit, tree and per-record source blob identity | Validate mechanically |
| Metadata extraction | Raw frontmatter and parsed projection per record | Validate coverage and parser limitations |
| Dependencies | Static local paths, capability references and evidence lines | Partial by design |
| Semantic overlap | Lexical candidate ranking vs HSO plugin owners | Screening only |
| Host portability | Static surface-to-registry mapping | No invocation evidence |
| Benchmark | Structural triage score | Not a behavior benchmark |
| Adoption | Deferred until evidence and GOV-01 approval | No activation |

The intake is not allowed to turn a source catalogue into execution permission. Knowledge can grow without granting runtime authority.
