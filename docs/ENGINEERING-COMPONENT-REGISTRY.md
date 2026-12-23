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


## OpenQodex — external engineering assurance candidate

| Field | Value |
|---|---|
| Component ID | openqodex-external-engineering-assurance-engine |
| Source repository | [openqodex/openqodex](https://github.com/openqodex/openqodex) |
| Exact source pin | 60e05b23d08b56926b1a5711b94f6bcc56840f75 |
| Version | 0.31.1 |
| Lifecycle | PROPOSED |
| Acceptance | PARTIAL |
| Runtime | NOT_CONNECTED |
| Child registration | PROPOSED_IN_PARENT_CATALOG_DRAFT_PR |
| Evaluation record | [OPENQODEX-CANDIDATE-EVALUATION-001](./OPENQODEX-CANDIDATE-EVALUATION-001.md) |

OpenQodex is classified as an EXTERNAL_ENGINEERING_ASSURANCE_ENGINE, not a ChatGPT plugin, skill, HACP orchestrator or approval authority. It is evaluated for scanner-only quality/security checks and local code-graph analysis, with AI review held behind a separate fail-closed HSO gate.

The candidate-pilot workflow is non-gating and uses no AI provider credential. The local pre-push hook is excluded as a mandatory control because the pinned implementation abstains on an incomplete review. AI-review completion, benchmark reproducibility, license closure, HSO adapter integration and independent CP-07 acceptance remain blockers. No runtime connection, capability promotion, merge or deployment is implied by this candidate record.
