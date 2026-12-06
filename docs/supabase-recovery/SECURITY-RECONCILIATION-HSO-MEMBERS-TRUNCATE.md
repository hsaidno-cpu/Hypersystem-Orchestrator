# Supabase Access-Control Reconciliation Finding

**Finding ID:** HSO-SEC-REC-001  
**Observed:** 2026-12-06  
**Environment:** Live Supabase project `ehgmtkkppmceaffhwcpc`  
**Status:** OPEN · production change not performed

## Observation

Read-only privilege checks returned:

| Check | Result |
|---|---|
| `anon` SELECT on `public.hso_members` | false |
| `authenticated` SELECT | true |
| `authenticated` INSERT | false |
| `authenticated` UPDATE | false |
| `authenticated` DELETE | false |
| `authenticated` TRUNCATE | **true** |
| `authenticated` REFERENCES | true |
| `authenticated` TRIGGER | true |
| RLS enabled | true |

The observed `hso_members_select_self` RLS policy only governs row-level SELECT. RLS does not filter `TRUNCATE`; the privilege is therefore outside the protection offered by that policy.

## Why this matters

The PostgreSQL privilege permits a session executing SQL as the `authenticated` database role to issue TRUNCATE against the membership table; TRUNCATE is not filtered by RLS. Whether a particular client surface can invoke that SQL operation depends on the exposed API path (ordinary PostgREST table endpoints do not expose a TRUNCATE verb). The grant is still broader than required and creates avoidable risk for any SQL execution path that uses this role. A row-level self-select policy does not neutralize the privilege.

This was identified while reconciling migration `20261124073651_hso_mission_control_hardening_and_notion_field_parity_v1`. Its timestamp-aligned source candidate contains `REVOKE ALL ... FROM anon` and `GRANT SELECT ... TO authenticated`, but it does not explicitly revoke non-SELECT table privileges from `authenticated`. Do not infer least-privilege state from those two statements alone.

## Required remediation proposal

Prepare a separate reviewed migration that:

1. Explicitly revokes table-level `TRUNCATE`, `REFERENCES` and `TRIGGER` from `authenticated` on `public.hso_members`.
2. Keeps only the intentionally required `SELECT` grant for `authenticated` (subject to existing RLS policy).
3. Verifies that `anon` has no table privileges and `service_role` retains the operational privileges it actually requires.
4. Adds a conformance test using `has_table_privilege` for SELECT/INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER.
5. Re-checks role grants after migration and confirms that default privileges do not reintroduce the unsafe permissions.

Example target assertion (test only; not executed as a production change):

```sql
select
  has_table_privilege('authenticated','public.hso_members','select') as select_allowed,
  has_table_privilege('authenticated','public.hso_members','insert') as insert_allowed,
  has_table_privilege('authenticated','public.hso_members','update') as update_allowed,
  has_table_privilege('authenticated','public.hso_members','delete') as delete_allowed,
  has_table_privilege('authenticated','public.hso_members','truncate') as truncate_allowed,
  has_table_privilege('authenticated','public.hso_members','references') as references_allowed,
  has_table_privilege('authenticated','public.hso_members','trigger') as trigger_allowed;
```

Expected target: SELECT true; every other privilege false. Test the exact intended policy and grants before applying anything.

## Execution boundary

No SQL was executed to alter grants. No production privilege, RLS policy, membership row, credential or secret was changed. Treat this finding as a blocker for production promotion until a separate exact-head reviewed fix and read-back evidence exist.
