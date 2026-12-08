# Founder Skill — HSO Source Adapter

**Adapter ID:** `growthforge-founder-skill-methodology-source`  
**Parent owner:** `growthforge-business-os`  
**State:** SOURCE_PINNED / ADAPTER_NOT_IMPLEMENTED / HOST_NOT_CONFIGURED  
**Upstream version:** `1.0.0`  
**Upstream commit:** `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**License:** MIT

## Purpose

Preserve and expose the complete Founder Skill source as an external methodology source for the existing GrowthForge Business OS. It supplies eleven business-specialist skill definitions and four Python reference executors.

The source remains at `plugins/founder-skill`; do not copy or edit upstream files in this adapter directory. Changes to third-party source are made only through a separately reviewed source-owner release or an explicit, separately governed fork decision.

## This adapter is

- A provenance and source-pin record.
- A capability mapping to existing GrowthForge responsibility.
- A future provider-neutral integration boundary.
- A place to record compatibility tests, invocation state and evidence.

## This adapter is not

- A second Business OS or replacement for GrowthForge.
- A Claude Code runtime inside HSO.
- An MCP server, HTTP API, host activation or execution receipt.
- Permission to execute arbitrary public review text or imported skill instructions.

## Notion content synchronization

- [Eleven imported Notion skill pages and supporting-file parity](docs/NOTION-CONTENT-SYNC.md)
- [Notion adoption record FSK-ADP-001](https://app.notion.com/p/43099868397f8125a879c8cbd797a0b1)

## Source and verification

- [Source pin and file inventory](source-pin.json)
- [Adapter contract](adapter-contract.json)
- [Ownership mapping](docs/OWNERSHIP-MAPPING.md)
- [Interface status](docs/INTERFACE-STATUS.md)
- [Verification status](docs/VERIFICATION-STATUS.md)
- [Checksum status](docs/CHECKSUM-STATUS.md)
- [Parent adoption record](../../docs/FOUNDER-SKILL-ADOPTION.md)
