# Supabase Migration Lineage Recovery Manifest

**Recovery ID:** HSO-SUPABASE-LINEAGE-RECOVERY-2026-12-06  
**Snapshot date:** 2026-12-06  
**Repository baseline:** `bab0665e817487f68274cb6dc93b15be6bef9440`  
**Recovery branch:** `fix/supabase-migration-lineage-recovery-20261206`  
**Supabase project:** `ehgmtkkppmceaffhwcpc`  
**State:** Source recovery staged for review. No production DDL, migration repair, database push, Edge Function deployment, secret rotation, or merge performed.

## 1. Reconciliation result

The live Supabase migration ledger returned 20 applied versions. The recovery branch now contains exactly 20 active `supabase/migrations/*.sql` files whose version/name basenames match that ledger:

- Applied versions missing or mismatched on the original `main` tree: 15.
- Active migration files on recovery branch: 20.
- Missing live-version filenames on recovery branch: 0.
- Extra active migration filenames on recovery branch: 0.

This is a **source-path and version-name reconciliation**, not proof that every reconstructed SQL file is byte-identical to the historical SQL originally executed.

## 2. Provenance classes

| Class | Count | Meaning |
|---|---:|---|
| Existing source already in baseline | 5 | Exact applied filename existed on audited `main` |
| Exact historical source restored from an open PR branch | 8 | Original SQL blob recovered from PR #22, #28 or #45 |
| Timestamp alias candidate aligned to applied version | 3 | Existing same-name SQL preserved as candidate, copied to applied timestamp; byte-identical original historical file not proven |
| Reconstructed from live PostgreSQL catalog/function definitions | 4 | Original migration bytes not found; replay-equivalent SQL reconstructed from live catalog and explicitly labelled |

## 3. Applied migration mapping

| Applied version | Migration name | Recovery provenance | Evidence / source |
|---|---|---|---|
| 20261124063356 | hso_mission_control_foundation_v1 | Existing source | Baseline `main`; original migration path retained |
| 20261124063509 | hso_mission_control_member_access_v1 | Existing source | Baseline `main`; original migration path retained |
| 20261124073651 | hso_mission_control_hardening_and_notion_field_parity_v1 | Timestamp alias candidate | Original `24074200` file preserved under `docs/supabase-recovery/source-candidates/`; aligned copy in active directory |
| 20261124112912 | hso_mission_control_intelligence_model_v2 | Exact historical restore | PR #22 source commit `4c87f80a9445d120996e346c9ad4b75e9f3553e2`; source blob `d9cf8e6741b9452e23509ee50af0f7674fbc9da5` |
| 20261124113659 | hso_mission_control_history_and_milestone_links_v1 | Exact historical restore | PR #22 source commit `4c87f80a9445d120996e346c9ad4b75e9f3553e2`; source blob `106d06a8009eee18ddfcb1cc337c818cae85e927` |
| 20261124114137 | hso_mission_control_milestone_target_and_execution_link_v1 | Exact historical restore | PR #22 source commit `4c87f80a9445d120996e346c9ad4b75e9f3553e2`; source blob `13ec982eb711fa66be44842bdb17b5f02e5a0f48` |
| 20261124114745 | hso_completion_criteria_baseline_v1 | Exact historical restore | PR #22 source commit `4c87f80a9445d120996e346c9ad4b75e9f3553e2`; source blob `b086ac511729bff04530294d494c4a9c40f95b3e` |
| 20261125010950 | hso_measurement_integrity_and_scope_governance_v1 | Exact historical restore | PR #22 source commit `4c87f80a9445d120996e346c9ad4b75e9f3553e2`; source blob `968c239734b9cb5d8b12bda6f354eb88d692a0ee` |
| 20261125023645 | hso_notion_webhook_vault_bootstrap_v1 | Exact historical restore | PR #22 source commit `4c87f80a9445d120996e346c9ad4b75e9f3553e2`; source blob `e6effe274730d028b1437a9fd7fb7a305964fb8d` |
| 20261125125004 | hso_rls_auto_enable_acl_lockdown_v1 | Exact historical restore | PR #28 source commit `51f0cfaeafd1ac37ed8c40236c3ddea61f14d20f`; source blob `c4bfa29d444edd9b7824a80c442f8629a638893a` |
| 20261126033330 | hso_migration_watchdog_foundation_v1 | Exact historical restore | PR #45 source commit `c3da39b6bba702dc411f7a1f125740731bffaf76`; source blob `361163576a60226404d0c2f39fd10f13798fcec8` |
| 20261126050958 | universal_ecosystem_atlas_v1 | Reconstructed from live catalog | `information_schema.columns`, `pg_constraint`, `pg_get_expr`, and trigger catalog captured 2026-12-06 |
| 20261126051036 | universal_ecosystem_atlas_security_indexes_v1 | Reconstructed from live catalog | `pg_indexes`, `pg_policies`, table RLS/force-RLS state and role privilege checks captured 2026-12-06 |
| 20261126051339 | universal_ecosystem_atlas_graph_navigation_v1 | Reconstructed from live catalog | `pg_get_viewdef`, `pg_get_functiondef`, view options and function ACLs captured 2026-12-06 |
| 20261127103414 | pre_rpeds_federation_registry_v1 | Existing source | Baseline `main`; original migration path retained |
| 20261127103727 | pre_rpeds_federation_service_role_policies_v1 | Existing source | Baseline `main`; original migration path retained |
| 20261127103922 | pre_rpeds_host_auth_refs_v1 | Timestamp alias candidate | Original `27105000` file preserved under `docs/supabase-recovery/source-candidates/`; aligned copy in active directory |
| 20261127105413 | pre_release_attestation_gate_v1 | Existing source | Baseline `main`; original migration path retained |
| 20261127123701 | pre_federation_vault_secret_bridge_v1 | Reconstructed from live function/ACL | `pg_get_functiondef(public.pre_federation_get_secret(text))`, `pg_proc.proacl`, and role privilege checks captured 2026-12-06 |
| 20261127163814 | pre_release_private_artifact_bucket_v1 | Timestamp alias candidate | Original `27143000` file preserved under `docs/supabase-recovery/source-candidates/`; aligned copy supported by live private bucket metadata |

## 4. Timestamp-alias handling

Three source files already present on baseline `main` had names that did not match the applied version recorded in Supabase. Their original contents were not discarded:

- `20261124074200_hso_mission_control_hardening_and_notion_field_parity_v1.sql`
- `20261127105000_pre_rpeds_host_auth_refs_v1.sql`
- `20261127143000_pre_release_private_artifact_bucket_v1.sql`

Each was copied to `docs/supabase-recovery/source-candidates/`, copied to the matching applied version filename in `supabase/migrations/`, and the mismatched original was removed only from the active migration directory. The archived candidate remains available for comparison. The exact historical byte stream associated with the earlier remote version has not been independently recovered.

The private bucket migration is effect-supported: live Storage metadata shows `pre-release-artifacts` as private, with a 100 MiB limit and the expected gzip/octet-stream MIME types, created on 2026-11-27 16:38:14 UTC. This confirms current state, not historical byte identity.

## 5. Atlas SQL reconstruction boundary

The following files are explicitly reconstructed, not recovered historical byte copies:

- `20261126050958_universal_ecosystem_atlas_v1.sql`: five Atlas tables, primary/unique/check/foreign-key constraints, generated full-text search vectors, and updated-at trigger function/triggers.
- `20261126051036_universal_ecosystem_atlas_security_indexes_v1.sql`: Atlas indexes, RLS + FORCE RLS, service-role-only grants and policies.
- `20261126051339_universal_ecosystem_atlas_graph_navigation_v1.sql`: `security_invoker=true` graph/source-health views, lexical search functions, recursive graph traversal and service-role-only execute grants.

The reconstruction inputs came from the live PostgreSQL catalog. These files are suitable as reviewable, replay-equivalent source candidates, but they still require a clean-database replay and schema-diff review before being declared reproducible.

## 6. Vault bridge reconstruction boundary

`20261127123701_pre_federation_vault_secret_bridge_v1.sql` reconstructs `public.pre_federation_get_secret(text)` and its ACL from the live function definition and catalog.

The live function is `SECURITY DEFINER`, uses an empty search path, and was verified executable by `service_role` only; `anon` and `authenticated` execution were false. No secret names or values beyond non-sensitive schema references are included in the migration. No vault contents were read or changed.

## 7. Deployed Edge Function source restoration

The recovery branch contains source read back from the live project and compared byte-for-byte against the returned deployed file contents:

| Function | Live version | Status | Source files restored | Exact source read-back |
|---|---:|---|---:|---|
| `hso-atlas-reconcile` | 2 | ACTIVE | `index.ts`, `deno.json` | PASS |
| `hso-migration-watchdog` | 5 | ACTIVE | `index.ts`, `core.ts`, `deno.json` | PASS |

Live bundle hashes captured during recovery:

- Atlas v2: `2c10563ad4a3ab59bd265cf4221d4607f1331ec67736ddfe7d36f5c442e35b96`
- Watchdog v5: `2c32108498aa7138a4b42ee6d32ae7d98773968489d0d0f668549f72e121a720`

`supabase/config.toml` now declares both deployed functions with `verify_jwt = false`, matching live configuration. The handlers themselves enforce custom tokens: Atlas checks `x-hso-sync-token` with a constant-time comparison; watchdog checks `x-hso-migration-token` through `hso_verify_migration_token`. This configuration must be reviewed together with the handler and secret provisioning; never expose service-role credentials.

## 8. Security evidence retained

The live readback confirmed:

- All five Atlas tables have RLS enabled and FORCE RLS enabled.
- Each Atlas table has a `service_role`-only ALL policy.
- `anon` and `authenticated` have no table SELECT/INSERT privileges on the Atlas physical tables.
- Both Atlas views use `security_invoker=true` and have SELECT access only for `service_role`.
- Atlas search and graph functions have EXECUTE access only for `service_role`.
- `pre_federation_get_secret(text)` has EXECUTE for `service_role`; no `anon` or `authenticated` execution.
- Separate P0 finding outside the Atlas tables: `authenticated` has `TRUNCATE` privilege on `public.hso_members` (RLS is enabled; authenticated INSERT/UPDATE/DELETE are false). PostgreSQL RLS does not constrain TRUNCATE. This was read back directly from live privileges and is recorded as an unresolved security blocker; no privilege was changed.

These observations are snapshot evidence for 2026-12-06, not a substitute for replay and automated permission tests.

## 9. Verification performed

- Compared the 20 live migration version/name pairs with active migration filenames in the recovery branch: **20/20 exact filename matches; 0 missing; 0 extra**.
- Read back every restored Atlas and watchdog Edge Function file from the recovery branch and compared it with the live deployed source: **5/5 exact matches**.
- Read back `supabase/config.toml` and confirmed the two additional function stanzas.
- Queried PostgreSQL catalog for columns, generated expressions, constraints, indexes, views, functions, triggers, RLS flags, policies and relevant grants.

## 10. Remaining gate — do not deploy yet

No SQL migration was replayed because the target project already contains these versions. No `supabase db push`, `migration repair`, production DDL, function deployment, secret rotation, merge or branch promotion was performed.

Before production promotion:

1. Obtain independent review of the reconstructed Atlas and Vault SQL, especially generated columns, grants, RLS and SECURITY DEFINER boundaries.
2. Create a disposable PostgreSQL/Supabase target matching the production Postgres major version and required Supabase extensions.
3. Replay all 20 migrations in exact version order into an empty target.
4. Compare the resulting schema, routines, triggers, indexes, policies, grants and view options against the 2026-12-06 live catalog snapshot.
5. Resolve the `hso_members` authenticated TRUNCATE grant under a separately reviewed migration; retain only the intentionally required membership read permission and add a negative privilege test.
6. Run Deno type checks/tests for the restored functions, then perform authenticated negative/positive tests using non-production credentials.
7. Inspect linked migration history with the Supabase CLI before any further production migration operation. Do not run a blind `db push` or mark versions repaired without an exact mismatch report.
8. Obtain exact GOV-01 approval bound to the PR head before merge, deploy or production migration actions.

**Overall state: SOURCE_PATH_RECONCILED; HISTORICAL_BYTE_IDENTITY_PARTIAL; CLEAN_REPLAY_NOT_RUN; SECURITY_BLOCKER_OPEN; PRODUCTION_DEPLOYMENT_NOT_AUTHORIZED.**
