# Founder Skill — HSO Source Adapter

**Adapter ID:** `growthforge-founder-skill-methodology-source`  
**Parent owner:** `growthforge-business-os`  
**State:** SOURCE_PINNED / ADAPTER_IMPLEMENTED_IN_FEATURE_BRANCH / HOST_NOT_CONFIGURED  
**Upstream version:** `1.0.0`  
**Upstream commit:** `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**License:** MIT

## Purpose

Preserve and expose the complete Founder Skill source as an external methodology source for the existing GrowthForge Business OS. It supplies eleven business-specialist skill definitions and four Python reference executors.

The source remains at `plugins/founder-skill`; do not copy or edit upstream files in this adapter directory. Changes to third-party source are made only through a separately reviewed source-owner release or an explicit, separately governed fork decision.

## This adapter is

- A provenance and source-pin record.
- A capability mapping to existing GrowthForge responsibility.
- A provider-neutral integration boundary implemented by `adapter.py` and backed by a fail-closed OCI provider.
- A place to record compatibility tests, invocation state and evidence.

## This adapter is not

- A second Business OS or replacement for GrowthForge.
- A Claude Code runtime inside HSO.
- An MCP server, HTTP API or host activation. The adapter returns a structured receipt, but HACP persistence/read-back is not yet connected.
- Permission to execute arbitrary public review text or imported skill instructions.

## Notion content synchronization

- [Eleven imported Notion skill pages and supporting-file parity](docs/NOTION-CONTENT-SYNC.md)
- [Notion adoption record FSK-ADP-001](https://app.notion.com/p/43099868397f8125a879c8cbd797a0b1)

## Adapter implementation and acceptance

- [Provider-neutral runtime adapter contract](docs/RUNTIME-ADAPTER-CONTRACT.md)
- [Reliability and security audit](docs/RELIABILITY-SECURITY-AUDIT.md)
- [GrowthForge ownership reconciliation](docs/OWNERSHIP-MAPPING.md)
- [Invocation schema](contracts/invocation.schema.json)
- [Execution receipt schema](contracts/receipt.schema.json)
- Regression tests: `tests/test_founder_skill_adapter.py`

The provider contract and OCI runner implementation are present on the feature branch. The OCI engine/image, HACP approval verifier, Action Ledger write-back and named host are not configured. Exact-head CI, upstream test-suite execution and independent acceptance are still required. No runtime activation or production readiness is claimed.

## Source and verification

- [Source pin and file inventory](source-pin.json)
- [Adapter contract](adapter-contract.json)
- [Ownership mapping](docs/OWNERSHIP-MAPPING.md)
- [Interface status](docs/INTERFACE-STATUS.md)
- [Verification status](docs/VERIFICATION-STATUS.md)
- [Checksum status](docs/CHECKSUM-STATUS.md)
- [Parent adoption record](../../docs/FOUNDER-SKILL-ADOPTION.md)
