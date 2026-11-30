#!/usr/bin/env bash
set -euo pipefail
: "${DATABASE_URL:?PostgreSQL 16 isolated CI service is required}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$ROOT/supabase/diagnostics/pre_rpeds_migration_rollback_fixture.sql"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$ROOT/supabase/migrations/20261128210000_pre_rpeds_package_runtime_acceptance_v2.sql"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -v phase=before -f "$ROOT/supabase/diagnostics/pre_rpeds_migration_rollback_assert.sql"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$ROOT/supabase/migrations/20261201090000_pre_host_runtime_attestation_v1.sql"
test "$(psql "$DATABASE_URL" -Atc 'select count(*) from public.pre_host_runtime_signing_keys')" = "0"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$ROOT/supabase/rollback/20261201090000_pre_host_runtime_attestation_and_pre_rpeds_acceptance.down.sql"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -v phase=after -f "$ROOT/supabase/diagnostics/pre_rpeds_migration_rollback_assert.sql"
echo ROLLBACK_REHEARSAL_PASS
