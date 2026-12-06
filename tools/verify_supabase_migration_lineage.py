#!/usr/bin/env python3
"""Check that checked-in Supabase migration filenames match the 2026-12-06 live ledger snapshot.

This is a repository-side inventory check only. It does NOT connect to Supabase,
verify remote migration status, parse SQL, or prove replay equivalence.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

EXPECTED = {
    "20261124063356_hso_mission_control_foundation_v1.sql",
    "20261124063509_hso_mission_control_member_access_v1.sql",
    "20261124073651_hso_mission_control_hardening_and_notion_field_parity_v1.sql",
    "20261124112912_hso_mission_control_intelligence_model_v2.sql",
    "20261124113659_hso_mission_control_history_and_milestone_links_v1.sql",
    "20261124114137_hso_mission_control_milestone_target_and_execution_link_v1.sql",
    "20261124114745_hso_completion_criteria_baseline_v1.sql",
    "20261125010950_hso_measurement_integrity_and_scope_governance_v1.sql",
    "20261125023645_hso_notion_webhook_vault_bootstrap_v1.sql",
    "20261125125004_hso_rls_auto_enable_acl_lockdown_v1.sql",
    "20261126033330_hso_migration_watchdog_foundation_v1.sql",
    "20261126050958_universal_ecosystem_atlas_v1.sql",
    "20261126051036_universal_ecosystem_atlas_security_indexes_v1.sql",
    "20261126051339_universal_ecosystem_atlas_graph_navigation_v1.sql",
    "20261127103414_pre_rpeds_federation_registry_v1.sql",
    "20261127103727_pre_rpeds_federation_service_role_policies_v1.sql",
    "20261127103922_pre_rpeds_host_auth_refs_v1.sql",
    "20261127105413_pre_release_attestation_gate_v1.sql",
    "20261127123701_pre_federation_vault_secret_bridge_v1.sql",
    "20261127163814_pre_release_private_artifact_bucket_v1.sql",
}
VERSION_RE = re.compile(r"^(\d{14})_[a-z0-9_]+\.sql$")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--migration-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "supabase" / "migrations",
    )
    args = parser.parse_args()

    if not args.migration_dir.is_dir():
        print(f"ERROR: migration directory not found: {args.migration_dir}", file=sys.stderr)
        return 2

    actual_list = sorted(p.name for p in args.migration_dir.glob("*.sql") if p.is_file())
    actual = set(actual_list)
    duplicate_versions: dict[str, list[str]] = {}
    for name in actual_list:
        match = VERSION_RE.match(name)
        if not match:
            print(f"INVALID FILENAME: {name}")
            return 1
        duplicate_versions.setdefault(match.group(1), []).append(name)

    duplicates = {version: names for version, names in duplicate_versions.items() if len(names) > 1}
    missing = sorted(EXPECTED - actual)
    extra = sorted(actual - EXPECTED)

    print(f"Expected applied migration files: {len(EXPECTED)}")
    print(f"Observed active migration files:  {len(actual_list)}")
    for name in sorted(EXPECTED):
        print(f"{'PRESENT' if name in actual else 'MISSING'} {name}")
    for name in extra:
        print(f"EXTRA   {name}")
    for version, names in duplicates.items():
        print(f"DUPLICATE VERSION {version}: {', '.join(names)}")

    if missing or extra or duplicates:
        print("FAIL: repository filenames do not match the recorded live ledger snapshot.")
        return 1

    print("PASS: active migration filenames match the 2026-12-06 live ledger snapshot (20/20).")
    print("NOTE: this does not prove SQL validity, original byte identity, remote ledger freshness or clean replay.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
