# HSO Live Edge Runtime Source Reconciliation

- **Observed repository main:** `838dc308dc033a47b708260c158799bb9b3a021f`
- **Observed at:** 2026-12-18T13:03:46.485+08:00
- **Source authority:** deployed Supabase Edge Function read-back from project `ehgmtkkppmceaffhwcpc`.
- **Purpose:** restore GitHub source lineage for already-deployed HSO functions. This is source reconciliation, not deployment or synchronization activation.

## Captured runtime functions

| Function | Deployed version | Status | Bundle SHA-256 | Baseline source disposition |
| --- | ---: | --- | --- | --- |
| `hso-atlas-reconcile` | 2 | ACTIVE | `2c10563ad4a3ab59bd265cf4221d4607f1331ec67736ddfe7d36f5c442e35b96` | Already byte-identical |
| `hso-decision-engine` | 7 | ACTIVE | `ff7f48ecc4d71b6363db2cb1909f76bf03ca16109e6b9d4cf43cbbe0184a8c6e` | Entire deployed source package absent from GitHub |
| `hso-github-webhook` | 4 | ACTIVE | `284745b86e90032aac44dd267e3948c98c59a05d14545d34a9e6bf9f33d0b1f4` | Deployed index.ts differs from GitHub |
| `hso-migration-watchdog` | 5 | ACTIVE | `2c32108498aa7138a4b42ee6d32ae7d98773968489d0d0f668549f72e121a720` | Already byte-identical |
| `hso-notion-webhook` | 5 | ACTIVE | `3a5ae30213ce978d0cc41aa29d58f1c8792e956efb8aceb806dc1044ea92aa2b` | Deployed index.ts differs from GitHub |
| `hso-reconcile` | 8 | ACTIVE | `6db7ddb35cb75d00888ef0c2e9c6a7265dbe9074eb84d73c11eb4322f33d891d` | Deployed index.ts differs from GitHub |

## Scope

1. Copy exact deployed files for `hso-notion-webhook`, `hso-github-webhook`, and `hso-reconcile` into canonical paths.
2. Restore deployed `hso-decision-engine`, previously absent from GitHub `main`.
3. Add manifest with deployed version/status/bundle hash plus per-file SHA-256, Git blob SHA and byte size.
4. Add regression tests for manifest completeness, unique/confined paths and byte/hash parity.
5. Add `[functions.hso-decision-engine] verify_jwt = false` to `supabase/config.toml`, matching its internal `x-hso-sync-token` gate and internal caller.

## Explicit non-scope

- No Edge Function is deployed, updated, disabled, invoked or reconfigured in live Supabase.
- No database table, migration ledger, RLS policy, secret, Vault entry, cron schedule, webhook subscription or provider connection is changed.
- Existing webhook-to-full-reconcile synchronous invocation, payload-digest conflict handling and missing durable worker lease/fencing remain separate defects.
- This source-preservation package does not activate HSO or BIM-SALABIM Notion ↔ GitHub synchronization.

## Follow-on sequence

- Reconcile the two repository migrations absent from the live migration ledger before any database migration.
- Design the durable HSO inbox claim/lease/fencing and asynchronous worker as a separate reviewed change.
- Add BSB source mappings/adapters in a separate change after canonical Notion source scope and provider credentials are configured.
- Run exact-head CI and tests, obtain independent review, and keep deployment separately authorized.
