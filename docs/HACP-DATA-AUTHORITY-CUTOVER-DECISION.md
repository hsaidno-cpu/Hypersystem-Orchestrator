# HACP Data Authority & Cutover Decision

**Decision ID:** HSO-HACP-DACD-001  
**Version:** 1.0.3  
**Status:** RATIFIED BY GOV-01 / IMPLEMENTATION NOT STARTED  
**Owner:** HSO / GOV-01  
**Inspection date:** 2026-11-30  
**Scope:** Notion execution history, Supabase Mission Control data services, HSO PostgreSQL 16 operational target  
**Implementation:** NOT STARTED  
**Approval:** GOV-01 ratification recorded on 2026-12-22 in the linked decision record. This ratification approves the logical authority model only; it is not authorization to provision, migrate, or cut over.

## 1. Executive decision

The target ownership model is:

- **HSO PostgreSQL 16:** the only canonical operational Action Ledger and authority for new HACP Action state, policy decisions, GOV-01 approvals, capability readiness, canonical event sequence, verification state and audit sequence.
- **Notion:** preserve existing execution history as a read-only historical archive after an accepted migration; continue as the human-readable governance, decision and project-control layer. It must not independently author new HACP Action status after cutover.
- **Supabase:** retain as a separate auxiliary service for identity/access, domain-specific data, integration adapters and rebuildable Mission Control projections where useful. It must not be a competing HACP Action Ledger or the canonical HACP event inbox after cutover.
- **Kestra:** retain its own separate execution metadata database. It must not own HSO Action, approval, policy, verification or closure state.
- **GitHub:** remain authoritative for source code, branches, commits, pull requests and CI evidence.

This is the proposed logical authority model. **The physical HSO PostgreSQL 16 host is not yet selected or provisioned.** The exact provider, infrastructure account/project, region, VM/instance ID, private endpoint and operations owner are unresolved blockers. P0.1 therefore remains BLOCKED pending GOV-01 ratification and a named infrastructure target.

## 2. Evidence snapshot

### 2.1 Notion historical execution ledger

Read-only inspection of the HSO Workflow Execution Ledger data source returned **9 historical records**:

- 5 records have an Audit URL.
- 5 records have an Execution Receipt URL.
- 0 records have a populated Head Commit SHA property.
- The records include historical PASS, PASS_WITH_CAVEATS, HOLD, BLOCKED, CI, manual verification, sandbox runtime and a blocked Remote MCP attempt.

These are historical records with different evidence completeness. They must not be rewritten as if they were created under HACP's future Action schema. Missing SHA, receipt or audit evidence must remain missing; no retroactive verification or reconstructed history may be invented.

Source: [HSO Workflow Execution Ledger](https://app.notion.com/p/42299868397f81c89570eeafc780bf91).

### 2.2 Supabase Mission Control project

Read-only project inspection returned:

| Attribute | Observed value |
|---|---|
| Project ref | `ehgmtkkppmceaffhwcpc` |
| Project status | ACTIVE_HEALTHY |
| Region | `ap-northeast-1` (Tokyo) |
| PostgreSQL engine | 17 |
| Engine version | `17.12.0.002` |
| Applied migrations | 20 |
| HSO source records | 8; all `not_configured` |
| HSO sync runs | 2 |
| HSO integration events | 0 |
| HSO source snapshots | 0 |
| HSO work items / executions / evidence / decisions | 0 / 0 / 0 / 0 |
| HSO members | 0 |
| HSO completion criteria | 12 |

The project is PostgreSQL 17, not the required PostgreSQL 16 target. It is a Supabase-managed project and must not be relabelled as the HSO-owned PG16 Action Ledger.

The public schema also contains separate, populated domains. Observed examples include migration inventory (54 runs, 10 sources, 745 paths, 735 blobs, 289 capabilities and 289 capability assessments), Universal Ecosystem Atlas (20 resources, 2 conversation captures, 14 relationships and 3 source cursors), and PRE records. Those are not HACP Action Ledger rows and must not be bulk-moved into the ledger simply because they reside in the same Supabase project.

The inspected foundation migration creates or supports `hso_sources`, `hso_sync_runs`, `hso_integration_events`, `hso_source_snapshots`, `hso_work_items`, `hso_executions`, `hso_evidence_records`, `hso_decisions`, `hso_prompt_artifacts` and `hso_notifications`. A separate access migration defines `hso_members` and Supabase Auth/RLS-based dashboard access. RLS is enabled on the inspected HSO tables; browser-facing members are read-only, with backend service-role writes.

Sources:
- [Mission Control README on main](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2/apps/mission-control/README.md)
- [Supabase foundation migration](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2/supabase/migrations/20261124063356_hso_mission_control_foundation_v1.sql)
- [Supabase access migration](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2/supabase/migrations/20261124063509_hso_mission_control_member_access_v1.sql)

### 2.3 PostgreSQL 16 infrastructure availability

The HSMART headquarters records PostgreSQL 16 CI/integration test evidence. It does not establish a deployed HSO database. The same infrastructure decision record keeps provider, region, cloud account, network, OIDC and secret-management choices separately gated; no authenticated hosting/deployment control plane is available in this inspection.

Therefore:

- PostgreSQL 16 **test compatibility** is evidenced.
- An HSO-owned PostgreSQL 16 **operational host** is NOT_IDENTIFIED.
- No endpoint, host ID, provider, region, backup target or restore receipt is claimed.
- The Supabase PG17 project is not a substitute.

## 3. Proposed target placement and ownership

Provision one dedicated PostgreSQL 16 instance as an HSO-controlled private database service. Preferred shape: a dedicated HSO-managed VM or private managed database under an HSO-controlled infrastructure account, isolated from the Mission Control UI, worker execution plane and Kestra persistence.

| Control | Proposed requirement | Current state |
|---|---|---|
| Service identity | `hso-core-db` | PROPOSED |
| Engine | PostgreSQL 16, exact minor version pinned | NOT_PROVISIONED |
| Provider / infrastructure account | HSO-controlled account with owner/admin and billing authority | NOT_SELECTED |
| Region / residency | Explicitly chosen by GOV-01 after latency, recovery and data-residency review | NOT_SELECTED |
| Host / instance ID | Dedicated VM or private managed PG instance | NOT_SELECTED |
| Network | Private endpoint; no public database listener; access only from approved HSO services and admin path | NOT_PROVISIONED |
| Transport / storage | TLS in transit, encrypted storage and encrypted backups | NOT_PROVISIONED |
| Recovery | Automated backups, WAL/PITR where supported, retention policy and tested restore | NOT_PROVISIONED |
| Operations | Named owner for patching, monitoring, capacity, backup verification and incident response | NOT_ASSIGNED |
| Separation | Separate from Supabase PG17 and Kestra's internal database | REQUIRED |

A provider, region or server is deliberately not guessed. The physical placement is a P0.1 infrastructure decision still requiring GOV-01. No paid service or infrastructure has been created by this proposal.

## 4. Notion history preservation contract

Notion history is preserved, not discarded or silently reinterpreted.

1. Export every ledger row and its stable Notion page ID, database/data-source identity, property values, rich text, relations, creation/edit timestamps and original URL.
2. Export each page's block tree and child content; preserve attachments and evidence links as references with source metadata. Do not copy credentials, secrets or raw restricted evidence into GitHub or a new archive.
3. Create a versioned export manifest containing the export timestamp, pagination/cursor completion, row count, page IDs, relation counts, attachment-reference inventory and canonical SHA-256 digest per exported record.
4. Preserve the original Notion values exactly. Store any future imported copy in a distinct legacy-history namespace, logically equivalent to `legacy_execution_records` plus its source/evidence references; do not force legacy records into the HACP Action state machine.
5. Preserve source identity fields such as `source_system=notion`, `source_page_id`, source URL, original timestamps, export batch ID, source digest and import/read-back digest.
6. Reconcile the expected 9 rows against exported/imported counts and per-record hashes, and verify relation/attachment references. Any missing page, truncated pagination, inaccessible child block or digest mismatch sets migration status to PARTIAL/BLOCKED.
7. Keep the original Notion database intact as a human-searchable read-only archive after cutover. No bulk delete, destructive schema replacement or archival removal is authorized.
8. Notion remains the human governance/decision documentation layer. It may link to HACP Action IDs and render read-only projections, but it must not be a second writer of canonical Action state after cutover.

A historical Notion status such as `SUCCEEDED`, `PASS` or `PASS_WITH_CAVEATS` is not automatically equivalent to HACP `VERIFIED`. Historical evidence is preserved as historical evidence.

## 5. Supabase role after cutover

Supabase is retained selectively; the whole project is neither migrated wholesale nor shut down as part of HACP cutover.

| Existing Supabase responsibility | Proposed role after HACP cutover | Authority rule |
|---|---|---|
| `hso_work_items`, `hso_executions`, `hso_evidence_records`, `hso_decisions` | Optional read-only Mission Control projections | Rebuildable from HSO PostgreSQL and authoritative source references; never write canonical HACP state |
| `hso_source_snapshots` | Optional source-observation snapshots for non-ledger domains or a rebuildable projection | Snapshot freshness/hash is not approval or Action state |
| `hso_sync_runs` | Auxiliary connector/projection job telemetry | Cannot close an HACP Action or attest verification |
| `hso_integration_events` | Retain for non-HACP domain integrations or transition archive; remove from the canonical HACP event-ingress path after cutover | HACP provider events must first be durably accepted into the HSO PostgreSQL inbox before acknowledgement |
| `hso_sources` | Optional source/federation registry projection; keep provider-specific identities authoritative at their owners | Cannot override GitHub, Notion or HSO identity authority |
| `hso_prompt_artifacts`, `hso_notifications` | Auxiliary derived artifacts/notifications where useful | No policy, approval or lifecycle authority |
| `hso_members` + Supabase Auth/RLS | Retain provisionally as Mission Control identity/access until a separate identity migration is approved and tested | Preserve least privilege, RLS and server-only privileged credentials; identity membership is not GOV-01 approval |
| `hso_migration_*`, `hso_atlas_*`, `pre_*` and other domain tables | Remain in their existing domain boundary unless a separate migration decision is approved | Do not bulk-transfer them into the HACP Action Ledger |

After cutover, the HACP write path is **provider/operator → HSO API → PostgreSQL inbox/ledger → outbox/projection → optional Supabase read model → Mission Control**. HSO API validates policy and approval before dispatch. PostgreSQL commit is the durable acceptance point; a Supabase projection or Edge Function success is not.

For any transitional webhook adapter, the sender must not acknowledge an HACP event as accepted until HSO PostgreSQL has durably persisted its provider/delivery identity and payload digest. Supabase must not become an asynchronous buffer whose loss can erase the only copy of an HACP event.

The Mission Control UI must not write directly to PostgreSQL or Supabase canonical-state tables. Commands go through the HSO API. Supabase Auth may remain the UI identity provider provisionally, but its session or member row cannot authorize an HACP action by itself.

## 6. Migration and cutover sequence

This sequence is a future implementation plan, not permission to execute it.

1. **Inventory freeze:** record a point-in-time inventory of Notion, Supabase tables, migration history, Edge Function versions, Auth/RLS policies, source IDs and active consumers.
2. **Backup/export:** obtain a verified Supabase backup and complete Notion export. Preserve original systems; record manifests and digests.
3. **Contract readiness:** complete P0.2 first so the legacy mapping target and canonical Action/Receipt/State definitions are fixed. Build migrations only after the owner accepts the target host and schema.
4. **Staging import:** load legacy Notion and only the explicitly selected Supabase operational records into staging tables on the HSO PG16 target. Do not copy unrelated Atlas, migration inventory, PRE or Auth data into the Action Ledger.
5. **Reconciliation:** compare source/export/import record counts, per-record hashes, relations, event delivery IDs, source cursors, references and timestamps. Missing or conflicting data blocks cutover.
6. **Shadow read:** run read-only comparison between the legacy Notion/Supabase views and HSO PostgreSQL. No dual-authoritative writes.
7. **Cutover freeze:** create and persist a unique `cutover_id`, current `authority_epoch`, and `cutover_phase=PRE_FREEZE` in the HSO control ledger before starting. Pause legacy Notion execution-ledger writes and HACP event dispatch; transition the marker through `WRITES_PAUSED`, drain or explicitly account for every in-flight operation, then persist `DRAINED`. Record the final source/event watermark only after the drain is proven.
8. **Final frozen export and row-level reconciliation:** while legacy writes remain paused, export the complete Notion ledger again using a complete pagination/cursor proof. Compare every frozen source row against the staged/imported row by stable Notion page ID and canonical record digest, including property values, timestamps, relations and evidence references. Import any changed or newly discovered rows into the legacy-history namespace, then repeat the comparison until every row matches. Persist the final export manifest, row count, per-record digests and comparison report; advance the marker to `FINAL_EXPORT_VERIFIED` only on exact match. A final event watermark or event reconciliation alone is not a substitute for this row-level comparison.
9. **Switch authority:** only after a separate exact-scope GOV-01 cutover execution approval has been validated and its nonce durably consumed, atomically advance the authority epoch and marker to `AUTHORITY_SWITCHED`; enable new HACP Action writes only through HSO API to PostgreSQL. Supabase becomes projection/auxiliary only; Notion remains historical archive and governance documentation.
10. **Post-cutover acceptance:** verify HSO PostgreSQL read-back, audit continuity, replay/deduplication, projection lag and Mission Control read-only behavior. Advance to `POST_SWITCH_VALIDATED` only after independent checks pass. Keep legacy systems intact through the agreed observation window.
11. **Abort and recovery:** before authority switch, an abort sets `ABORTED` and leaves the legacy authority unchanged. After switch, stop intake/dispatch and recover or forward-fix from PostgreSQL backup/WAL and durable inbox/outbox. If the persisted marker is missing, contradictory, or cannot establish which authority epoch owns writes, fail closed: stop writes and dispatch, quarantine new actions, inspect durable audit/DB state, and require GOV-01-directed recovery. Never infer the cutover side from process memory or silently resume writes to Notion/Supabase.

The durable marker must be transactionally persisted and independently readable. Allowed phases are `PRE_FREEZE`, `WRITES_PAUSED`, `DRAINED`, `FINAL_EXPORT_VERIFIED`, `AUTHORITY_SWITCHED`, `POST_SWITCH_VALIDATED`, `ABORTED`, and `RECOVERY_REQUIRED`. Every transition records `cutover_id`, prior/new `authority_epoch`, actor, timestamp, source/export digest, event watermark, evidence reference and reason. A restart must resume only from a validated persisted phase; ambiguous state is a hard stop.

**Authority separation:** GOV-01 ratification of this logical data-authority model is a governance decision only. It does not authorize a physical host, schema migration, final export/import, write freeze, authority switch or operational cutover. Cutover execution requires a separate approval bound to a unique Action ID, exact source/target, operation, current base/head or schema digest, cutover ID, authority epoch, frozen export manifest/digest, rehearsal evidence, scope digest, expiry and one-time nonce. The approval service and nonce-consumption store must already be durable and independently verified before any cutover write is paused or switched. No ratification may be interpreted as cutover authorization.

No historical records or Supabase tables are to be deleted as part of the first cutover.

## 7. P0.1 acceptance conditions

P0.1 is a combined technical reconciliation and governance gate. The technical baseline may be marked reconciled when exact refs, dependency order, file overlaps, HSO responsibility boundaries, SOM interface semantics and the logical data-authority proposal are consistent. **P0.1 is not accepted** until every non-compensable governance/infrastructure gate is evidenced:

- PR #66 and PR #78 are recorded as merged to current main; their merges are not treated as live HSAR invocation or SOM operational acceptance.
- PR #69 is based on the exact current main SHA, all catalog/distribution/architecture/unit tests pass on its exact head, publisher integration evidence is read back, and required review plus GOV-01 disposition are complete.
- PR #70 is based on the refreshed PR #69 dependency head, all exact-head checks pass, stale SOM acceptance language is corrected, and HACP/SOM responsibility and interface boundaries are linked.
- GOV-01 explicitly ratifies this data-authority decision.
- A real HSO-controlled PostgreSQL 16 target is named by provider/account, region, host/instance ID and private endpoint; ownership and operational responsibility are confirmed.
- Backup, restore, network, TLS, storage encryption and least-privilege access requirements are accepted.
- Notion historical records and Supabase data domains have a versioned preservation/migration map, complete export/read-back criteria, no-dual-write rule, rollback and links from the HACP control page.
- The physical PostgreSQL 16 target and the source-authority decision are not inferred from the connected Supabase PostgreSQL 17 project or from prior CI compatibility tests.

Current PR status, exact SHAs and CI evidence are maintained in the dated P0.1 checkpoint in [HACP P0 Reconciliation & Contract Freeze](HACP-P0-RECONCILIATION-AND-CONTRACT-FREEZE.md). Do not reuse CI from an earlier head.

Until these conditions pass: P0.1 = BLOCKED; P0.2 = NOT STARTED. This decision proposal does not authorize merge, hosting procurement, credential provisioning, database migration, Kestra installation, production deployment or autonomy expansion.

## 8. Governance and change control

- GOV-01 is the sole HSO human decision authority; no implicit second approver is introduced.
- Every approval must bind to the exact change/Action ID, repository/target, operation, base and head SHA, scope/digest, CI/evidence digest, expiry and one-time nonce when the approval service exists.
- A changed commit, target, migration scope, policy or evidence invalidates the earlier approval.
- This proposal is not itself an approval receipt. No signed approval, durable nonce consumption or HACP Approval adapter is claimed.
- Any material change to this decision requires a new version and synchronized GitHub/Notion read-back.

## 9. Evidence and limitations

This decision proposal is based on read-only evidence inspected on 2026-11-30. It is a point-in-time snapshot, not a live guarantee that project metadata, table counts or infrastructure remain unchanged. The 9 Notion records and Supabase counts must be re-enumerated with complete pagination and consistent snapshots during migration preparation.

No HACP runtime, PostgreSQL 16 operational host, database migration, Kestra installation, credential change, production deployment or autonomy increase was performed.


## 10. Historical evidence refresh — 1 December 2026 (superseded by §11)

This is a read-only control-plane reconciliation update. It does not revise or ratify the proposed authority decision.

- HSO main is now 2ef1837ab1487b0179aa7984a7a063f1c103da90. PR #66 is merged; PR #78 HSAR-SOM is merged but its resolver remains planning-only and does not grant execution, approval or Action-state authority.
- PR #69 ESRO has been rebased onto current main at 5be5f8bb2708a707e5fb9727157392d1383d1dca. ESRO remains snapshot_only, private, pending a canonical Git source, and non-installable. Its exact-head CI has not yet been evidenced after this rebase.
- PR #70 HACP is being reconciled as a dependent documentation change above the refreshed #69 branch. Neither PR is merged or approved by this checkpoint.
- The prior 30 November infrastructure inspection remains a historical snapshot: the connected Supabase project was PostgreSQL 17.12, not the HSO PostgreSQL 16 target; the physical HSO PG16 provider/account/region/host/private endpoint remains NOT_SELECTED.
- The Notion Execution Ledger's 9 historical records remain preservation obligations. No export/import, historical status translation, dual-write or deletion occurred.
- GOV-01 ratification of this decision remains pending. No host was selected, purchased or provisioned; no Supabase schema, credential, Edge Function or production data was changed.

**Current disposition:** PROPOSED / GOV-01 RATIFICATION PENDING / PHYSICAL PG16 TARGET NOT_SELECTED / P0.1 BLOCKED. Re-enumerate the Notion and Supabase records with complete pagination and consistent snapshots before any migration plan is accepted. The 30 November counts must not be treated as a live guarantee.


## 11. Cutover control hardening — 6 December 2026

This version clarifies the final-freeze integrity boundary and restart-safe authority transition. The decision remains PROPOSED / GOV-01 RATIFICATION PENDING; this update does not ratify the model or authorize a cutover.

- A final complete Notion export and row-level per-record digest comparison is mandatory after legacy writes are paused and in-flight operations are drained. Changed/new rows must be imported and re-compared before the authority switch.
- A durable `cutover_id`, `authority_epoch`, and `cutover_phase` identify the exact side of the handoff after process interruption. A missing or contradictory marker forces `RECOVERY_REQUIRED` and stops writes/dispatch.
- Ratification of the logical data-authority model and authorization to execute a migration/cutover are separate GOV-01 decisions. The latter requires a distinct exact-scope Action approval and durable nonce consumption after rehearsal.
- No physical PG16 target has been selected or provisioned; no export freeze, migration, authority switch or production effect has occurred.

## 12. GOV-01 ratification and current authority disposition — 22 December 2026

This append-only checkpoint records the formal human ratification of this decision. It supersedes the prior `PROPOSED / GOV-01 RATIFICATION PENDING` status in version 1.0.2. The earlier sections remain the decision's substantive authority model and preservation/cutover requirements.

### 12.1 Ratification receipt

- Decision: **RATIFIED** — HSO-HACP-DACD-001 v1.0.2.
- Ratifying authority: GOV-01, by explicit instruction in the connected conversation on 22 December 2026 (Asia/Makassar).
- Notion decision record: [HSO-GOV01-DACD-RATIFICATION-20261222-001](https://app.notion.com/p/43e99868397f816db8cee1e43f38b647?pvs=204).
- Ratification scope: the logical system-of-record and ownership model in §§1–8, including one HSO-owned PostgreSQL 16 canonical HACP Action Ledger after a separately authorized and accepted cutover.
- Implementation status: **NOT STARTED**.
- Physical infrastructure status: **NOT SELECTED / NOT PROVISIONED**.
- Cutover authorization: **NOT GRANTED**.
- Cryptographic approval signature or runtime nonce-consumption receipt: **NOT CLAIMED**.

### 12.2 Ratified authority boundaries

The ratified model is:

1. HSO-owned PostgreSQL 16 is the sole canonical operational authority for HACP Action identity/state, policy decisions, GOV-01 approvals, capability-readiness state, canonical event sequence, verification and audit after controlled cutover.
2. Notion remains the human governance, decision, roadmap and project-control layer; historical execution records must be preserved and become a read-only archive after accepted migration. Notion must not author new canonical HACP Action state after cutover.
3. Supabase remains an auxiliary identity/access, domain-data, integration and rebuildable projection service. It is not a second HACP Action Ledger or canonical HACP event inbox.
4. Kestra retains only its own scheduler/workflow/execution metadata. It has no authority over HSO Action, policy, approval, verification or closure.
5. GitHub remains authoritative for engineering source, repository history and CI evidence.

The connected Supabase PostgreSQL 17.12 project is not the ratified HSO PostgreSQL 16 target and must not be repurposed as a shortcut.

### 12.3 Explicit non-authorization

This ratification does not authorize provider/account/region/host selection on GOV-01's behalf; procurement or billing; PostgreSQL 16 provisioning; network, firewall, DNS, TLS, secret or credential changes; schema migration or DDL against an operational target; data export/import; write freeze, in-flight drain, dual-write, authority-epoch change or cutover; deployment or activation of workers/adapters; protected merge or production release; or autonomy expansion.

Any cutover requires a separate one-time GOV-01 execution approval bound to a unique Action ID, exact source/target and operation, source/schema digest, cutover ID, authority epoch, frozen export manifest and digest, rehearsal evidence, scope digest, expiry and nonce. Durable nonce consumption and independent read-back must be implemented and verified before write pause or authority switch.

### 12.4 Updated P0 disposition

The **GOV-01 ratification requirement** in P0.1 is now satisfied by the linked human decision record. This closes only that one acceptance item.

P0.1 remains **BLOCKED** until the current-main technical reconciliation and required review/CI evidence are complete, an HSO-controlled PostgreSQL 16 physical target is selected and technically accepted, and network/security/backup/restore/preservation requirements are evidenced. P0.2–P0.4 remain subject to their sequential gates. No P0 implementation or cutover is implied by this ratification.

### 12.5 Repository ref reconciliation

At the time of this checkpoint, HSO `main` was read at `ae34ec58eab118afccdebd8859ba4956310fd8ad`. PR states were independently read as:

| PR | Observed disposition |
| #66 | CLOSED / MERGED 2026-11-30T04:51:28Z / merge `ad2fae9a52ada358f633dcf28709a480b2af1eb4` |
| #69 | CLOSED / MERGED 2026-12-02T01:42:24Z / merge `bab0665e817487f68274cb6dc93b15be6bef9440` |
| #70 | CLOSED / MERGED 2026-12-10T03:54:33Z / merge `c7fb3f0eaa1f6138e52e12053fae1fc49ea07704` |
| #78 | CLOSED / MERGED 2026-12-01T12:56:59Z / merge `f981111c4571e2925e20fa71875e030c7275f558` |
| #110 | CLOSED / MERGED 2026-12-19T15:48:24Z / merge `ae34ec58eab118afccdebd8859ba4956310fd8ad` |

These are repository integration facts only. They do not establish specialist host invocation, live dispatch, database deployment or operational acceptance.

**Ratification invariant:** one canonical HACP Action Ledger; no second HSO operational authority; no cutover before separate exact-scope approval and durable replay protection.
