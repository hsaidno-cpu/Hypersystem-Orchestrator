# HSO Engineering Component Registry

This catalog tracks platform-level engineering components that support HSO and HSMART. It is deliberately separate from `catalog/plugins.json`: an integration bridge, adapter, ledger or runtime service is not automatically a ChatGPT plugin identity.

## Ownership and evidence model

- The child repository owns component implementation and its own tests/releases.
- The HSO parent repository owns ecosystem-level identity, relationship and acceptance status.
- Registration does not imply host connectivity, deployment, release readiness or authorization to execute.
- Each status is tied to an observed source head and evidence URLs.
- Changes to this registry are reviewed through the normal HSO repository PR and GOV-01 process.

## Current component

### HSO Obsidian Knowledge Bridge

| Field | Value |
|---|---|
| Component ID | `hso-obsidian-knowledge-bridge` |
| Source repository | [hso-obsidian-knowledge-bridge](https://github.com/hsaidno-cpu/hso-obsidian-knowledge-bridge) |
| Visibility | Private |
| Version | 0.1.0 baseline; no release tag |
| Lifecycle | IMPLEMENTATION_BASELINE |
| Acceptance | PARTIAL |
| Runtime | NOT_CONNECTED |
| Child PR | [#1 (draft)](https://github.com/hsaidno-cpu/hso-obsidian-knowledge-bridge/pull/1) |
| Exact source head | `de70b0042c4147e86c60e1e8a4563d06e47cfafb` |

The bridge provides authenticated Obsidian REST/MCP adapters, Markdown/frontmatter parsing, SHA-256 provenance, a SQLite sync ledger, three-way conflict classification, proposal-only writes, an Ed25519 GOV-01 approval gate, GitHub Actions provenance verification, a metadata-only Supabase event sink and a provisional read-only HSAR adapter.

### Authority boundaries

Obsidian is a knowledge workspace for human and agent navigation. HSAR remains authoritative for ecosystem entity identity. GitHub remains authoritative for component source and CI evidence. Supabase is an operational metadata projection, not a second note database. GOV-01 remains the only approver for governance-sensitive existing-note updates.

### Acceptance

The exact-head GitHub Actions runs succeeded on 2026-12-01:
- [Push CI run 46552983075](https://github.com/hsaidno-cpu/hso-obsidian-knowledge-bridge/actions/runs/46552983075)
- [Pull request CI run 46552976736](https://github.com/hsaidno-cpu/hso-obsidian-knowledge-bridge/actions/runs/46552976736)

Both target the exact head above and completed typecheck, 6 test files / 24 tests, and build successfully.

All ten host-dependent acceptance criteria remain PARTIAL. No actual Obsidian vault connection, live MCP handshake, live note creation, real concurrent-edit conflict, live disconnect recovery, live stale-ETag test, Supabase provisioning or canonical HSAR API conformance is claimed. Existing-note writes remain disabled until conditional-write behavior is verified on a disposable note at the target host.

The machine-readable record is [catalog/engineering-components.json](../catalog/engineering-components.json), validated by [contracts/engineering-component-catalog.schema.json](../contracts/engineering-component-catalog.schema.json).


### HSO OpenClaw Bridge

| Field | Value |
|---|---|
| Component ID | `hso-openclaw-bridge` |
| Source repository | [hso-openclaw-bridge](https://github.com/hsaidno-cpu/hso-openclaw-bridge) |
| Visibility | Private |
| Version | 0.1.0 |
| Lifecycle | IMPLEMENTATION_BASELINE |
| Acceptance | PARTIAL |
| Runtime | NOT_CONNECTED |
| Child PR | [#1 (draft)](https://github.com/hsaidno-cpu/hso-openclaw-bridge/pull/1) |
| Exact source head | `88a90cd2437b22cea5bc1fe70c1412902d9e6191` |
| Exact-head CI | [run 46792462161](https://github.com/hsaidno-cpu/hso-openclaw-bridge/actions/runs/46792462161), Node 24.22.1 and 26.12.1, PASS |

The component is an external agent-runtime integration bridge, not a ChatGPT plugin identity. OpenClaw owns its Gateway, channel connectors, agent sessions and local host configuration. HSO retains capability eligibility, routing, policy, GOV-01 authorization, dispatch, verification and closure. HSAR remains the identity and provenance registry.

The 0.1.0 source baseline exposes only two local MCP tools: `hso_bridge_status` and `hso_plan_preview`. The latter is restricted to a synthetic SANDBOX target. The bridge makes no outbound request to HSO, does not listen on a network port, and exposes no shell, filesystem write, repository mutation, deployment or credential operation.

The exact-head CI also passed two real MCP stdio client/server integration tests and npm audit reported zero vulnerabilities. Actual OpenClaw Gateway installation/probe, MCP Inspector acceptance, HSO API/OIDC connection, GOV-01 permit validation, signed invocation receipt and independent target read-back remain NOT_RUN or BLOCKED. The machine-readable entry therefore remains `PROPOSED_IN_PARENT_CATALOG_DRAFT_PR`, with runtime `NOT_CONNECTED`.

See the [OpenClaw integration proposal](OPENCLAW-BRIDGE-INTEGRATION-PROPOSAL.md), [registration checklist](OPENCLAW-BRIDGE-REGISTRATION-CHECKLIST.md), and the [child implementation PR](https://github.com/hsaidno-cpu/hso-openclaw-bridge/pull/1).
