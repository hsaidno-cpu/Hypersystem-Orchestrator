# Corpus Source Inventory and Ownership Baseline — 2026-12-06

**State:** partial inventory from GitHub main trees, Notion saved views and live Supabase metadata. This is not an exhaustive source fullscan.

## Observed inventory

| Surface | Dataset / table | Observed records | State |
|---|---|---:|---|
| Notion Atlas | Resource Registry | 20 | Saved view complete; source ingestion cursor partial |
| Notion Atlas | Relationship Registry | 14 | Saved view complete; source ingestion cursor partial |
| Notion Atlas | Conversation Capture | 2 | Manual bootstrap records |
| Notion SDGDS | Terminology Registry | 25 | Canonical content is GitHub JSON |
| Notion HSAR | Component Registry | 82 | Reconcile with older Atlas note that mentions 41 |
| Notion HSO | Evidence Registry | 31 | Evidence index; links alone do not prove PASS |
| Notion HSAR | Change & Evidence Ledger | 11 | Change/evidence projection |
| Supabase | `hso_atlas_resources` | 20 | Live exact count |
| Supabase | `hso_atlas_relationships` | 14 | Live exact count |
| Supabase | `hso_atlas_conversation_captures` | 2 | Live exact count |
| Supabase | `hso_atlas_source_cursors` | 3 | All have pagination_complete=false and partial status |
| Supabase | `hso_atlas_conflicts` | 0 | No recorded conflicts; does not prove no conflicts exist |
| Supabase | `hso_sources` | 8 | All eight observed source rows are not_configured |

Saved views returned no additional pages for the above counts. Notion SQL/rows-mode enumeration was unavailable because the workspace query allowance was exhausted; therefore this is not a complete Notion workspace inventory.

## Canonical ownership

| Domain | Canonical authority | Projection/consumer |
|---|---|---|
| HSMART implementation | HSMART GitHub repository | HSAR/Atlas reference |
| HSO implementation and catalog | HSO GitHub repository | HSAR/Atlas reference |
| Terminology | HSMART `docs/glossary/terms.json` (SDGDS) | Notion SDGDS |
| Component anatomy | Accepted HSAR contracts and evidence-backed records | Notion HSAR registry; Atlas links |
| Resource identity and graph | Atlas Resource/Relationship Registry | Supabase Atlas projections |
| Runtime/operational status | Live Supabase state and verified runtime receipts | Mission Control/Atlas |
| Human decisions | Approved governance record | Notion knowledge projection |

## Reconciliation issues

1. HSMART SDGDS progress JSON still describes PR #29 as OPEN even though GitHub records it as merged on 2026-11-23. Update the progress ledger only through a reviewed source change.
2. Atlas notes refer to a prior HSAR inventory count of 41 while the current Notion Component Registry view returns 82. Reconcile identities, lifecycle, duplicates and the counting denominator; do not delete records based on the count difference.
3. Live Atlas source cursors for resources, relationships and conversations are all partial, with no successful full-sync timestamp. Do not mark source freshness COMPLETE.
4. The eight observed Mission Control source rows are not_configured.
5. Live Supabase migration history includes Atlas and migration-watchdog migrations that are absent from the checked-in HSO migration directory. The deployed `hso-atlas-reconcile` v2 function source is also absent from the HSO repository tree. Restore and reconcile these before adding schema.
6. Supabase has `vector` available but not installed. No embedding model, dimension or retrieval evaluation baseline is approved.
7. The only observed storage bucket is private `pre-release-artifacts`; no corpus object-storage bucket exists.
8. Current `hso_members` query returned no membership rows. Any retrieval endpoint must fail closed until authorized membership is provisioned and tested.
9. No passive global conversation capture is evidenced; the two Atlas captures are manual seed records.

## Source boundaries

- HSMART repository: https://github.com/hsaidno-cpu/HSMART
- HSO repository: https://github.com/hsaidno-cpu/Hypersystem-Orchestrator
- SDGDS registry: https://github.com/hsaidno-cpu/HSMART/blob/main/docs/glossary/terms.json
- HSAR accepted contract: https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/main/docs/hsar/HSAR-REGISTRY-AND-OPERATING-CONTRACT.md
- Atlas Resource Registry: https://app.notion.com/p/42499868397f81e591fcee97ba12b552
- Atlas Relationship Registry: https://app.notion.com/p/42499868397f81daafb9f04365e303af
- Atlas Conversation Capture: https://app.notion.com/p/42499868397f81e1a517f9d19d5bcf40
- SDGDS Notion: https://app.notion.com/p/42199868397f81878cd6c5de0b2f20b9
- HSAR Component Registry: https://app.notion.com/p/42399868397f815f894bd69b56936d4e
- HSO Evidence Registry: https://app.notion.com/p/42299868397f816ab7efd69ae66e3a77
- HSAR Change Ledger: https://app.notion.com/p/42399868397f812b88ddf4da6e023f08
