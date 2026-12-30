# HSO Composio Provider Adapter

**Adapter ID:** `hso.external-provider.composio`  
**Status:** DESIGN / HOSTED READ-ONLY PROBE COMPLETE / HSO RUNTIME NOT IMPLEMENTED

This directory reserves the HSO integration boundary for Composio. It does not vendor the Composio SDK, store credentials, create a second Action Ledger, or dispatch arbitrary tool slugs.

## Authority

- HSO/HACP owns Action, Plan, PolicyDecision, GOV-01 approval, canonical state, retry ownership, evidence acceptance and closure.
- Composio provides external application connectivity and tool execution.
- Each external provider remains authoritative for its own records.
- A provider response is an observation, never an HSO verification decision.

## Contract reuse

The adapter MUST reuse:
- `contracts/HACP-ENGINEERING-AUTOMATION-ADAPTER-CONTRACTS.md`
- `contracts/schemas/hacp-engineering-automation-envelope.schema.json`
- `contracts/schemas/hacp-engineering-automation-receipt.schema.json`

Do not fork these schemas or add Composio-specific root fields to their closed envelope. Store tool-slug mappings, connection references and provider-specific settings in a versioned HSO-controlled capability/adapter configuration. Credentials must remain outside source, Action envelopes, receipts and logs.

## First profile: GitHub read-only

Allowlisted operations are limited to repository metadata, commit, tree, content at exact ref, branches, PR list/detail and check runs. Mutating GitHub tools are denied. The hosted Composio probes are documented in `docs/integrations/COMPOSIO-ADAPTER-IMPLEMENTATION.md` and `evidence/composio/wp03-github-readonly-vertical-slice.json`.

## Required implementation behavior

1. Accept only a validated HACP envelope and HSO policy decision.
2. Resolve tool slug from a pinned allowlist, never caller input.
3. Resolve a named Composio connection through the approved auth boundary.
4. Build provider arguments from validated target/scope fields.
5. Enforce exact SHA for source and CI evidence operations.
6. Normalize provider errors and retain provider-native references.
7. Emit an HACP-compatible execution receipt.
8. Let HSO own retries, idempotency, reconciliation and Action state.
9. Independently read back target state before evidence acceptance.
10. Fail closed on unknown tool, schema drift, missing connection, scope mismatch or ambiguous outcome.

## Not implemented / not accepted

No HSO runtime transport, deployed worker, production credential flow, Notion sync, Slack notification, cross-app transaction, automated retry worker, or Capability Registry registration is claimed by this directory's presence.
