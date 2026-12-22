# ASC-G1 — Registry Reconciliation & Discovery

**Gate:** ASC-G1  
**Component:** HSO.ASC-001  
**Implementation status:** READ_ONLY_RECONCILIATION_IMPLEMENTED_ON_STACKED_BRANCH  
**Acceptance status:** BLOCKED_NOT_ACCEPTED  
**Mode:** READ_ONLY_RECONCILIATION  
**No host activation, specialist invocation, repository write, Notion write or authority promotion is included.**

## 1. Objective

ASC-G1 establishes a traceable baseline across four distinct identity and evidence layers:

1. HSO plugin catalog identity and declared source state.
2. Canonical source repository, exact commit, submodule/pin, package and release lineage.
3. HSAR component identity and knowledge/evidence projection.
4. HSO runtime capability identity, exact adapter and route references.

A route can be syntactically correct while referring to a plugin whose canonical source, exact package version, host adapter or runtime invocation is unknown. ASC-G1 makes those conditions visible before any dispatch path is unlocked.

The gate does not attempt to make every catalog identity executable. It reconciles the identities that can be linked, preserves unresolved records as first-class findings, and avoids promoting an incomplete record into a stronger claim.

## 2. Authority and source precedence

| Source | Owns | Does not prove |
|---|---|---|
| HSO GitHub and pinned source repositories | Engineering code, manifests, schemas, source commit, repository pin, CI and release history | Plugin Creator package deployment or host invocation unless separately evidenced |
| Plugin Creator exact-ID package/release read-back | Package identity, package version, release ID and package inventory | Canonical Git source, source commit, per-file parity, host invocation or production readiness |
| HSAR Component Registry in Notion | Component identity, anatomy, responsibilities, relationships, evidence annotations and source references | Canonical implementation source; it is a knowledge projection |
| HSAR source/release working directive | Reported package read-back and explicit reconciliation blockers | A signed source manifest or canonical engineering contract |
| HSMART HSAR consumer contract | HSAR/HSMART boundary, six spearhead roles, lifecycle and handoff semantics | Proof that a named specialist was invoked in the current host |
| HSO runtime capability registry | Declared handler/adapter identity, operation and static permission metadata | Live host readiness, successful invocation or accepted operational capability |

GitHub remains the engineering source of truth. Notion may describe or project a component, but a Notion row cannot overwrite a GitHub source SHA or prove implementation that has not been read back.

The HSMART consumer contract read from HSMART main at commit 26bf979401499b503fc33f1dbe3247f495ad5659 is marked proposed in that repository. It is a specialist-role reference, not a grant of runtime authority.

## 3. Snapshot scope and coverage

The source baseline is HSO main at commit bab0665e817487f68274cb6dc93b15be6bef9440, with HSMART main at commit 26bf979401499b503fc33f1dbe3247f495ad5659.

| Registry / source | Observed records | Meaning |
|---|---:|---|
| HSO catalog/plugins.json | 28 | Catalog identities, not 28 executable specialists |
| HSO catalog/repositories.json | 12 | Repository/source records, including parent, related, candidate and private sources |
| HSO descriptor registry | 26 registered + 2 pending | Separate descriptor/registration snapshot; must be reconciled against 28 catalog rows |
| HSAR Component Registry | 83 | 4 Plugin, 3 Orchestrator, 13 Skill, 58 Sub-skill, 2 System, 2 Platform and 1 Contract records |
| HSO runtime capability registry | 4 | Two normal sandbox handlers, one test-only fault injector and one exact SKILL ANALYZER Remote MCP capability |
| HSO routing policy | 10 task types | Declared route ownership and required capability IDs |

The snapshots are preserved in:

- evidence/asc-g1/hsar-component-registry-snapshot-2026-12-07.json
- evidence/asc-g1/hsar-0.6.8-reconciliation-directive-2026-12-03.json
- evidence/asc-g1/private-repository-readback-2026-12-07.json
- evidence/asc-g1/source-baseline-manifest-2026-12-07.json

These are dated input snapshots. They are not substitutes for refreshing the source before future reconciliations. The HSAR Notion export did not expose a signed export manifest or immutable per-row revision token; this limitation is recorded in the evidence snapshot.

### Candidate source snapshot — 22 December 2026

The 7 December 2026 HSO-main source baseline remains preserved unchanged as historical evidence. The CREO integration review uses a separate candidate source baseline:

- `evidence/asc-g1/source-baseline-manifest-2026-12-22.json`
- Branch: `feat/creo-hso-integration-20261222`
- Exact frozen HSO parent commit: `e837ef9649ada6c89b88c292604b5015322aa212`
- Candidate catalog population: 31 plugin identities, including CREO.
- The candidate baseline pins the exact Git blob SHA of every HSO file in its manifest; the historical main baseline is not rewritten.

This candidate snapshot is branch-scoped and review-only. It is not a new accepted main baseline, does not update the historical HSAR Component Registry snapshot, and does not imply descriptor, runtime, host-invocation or ASC-G1 gate acceptance. The 83-row HSAR component read-back remains the frozen 7 December snapshot; post-snapshot HSO identities continue to be classified as `NO_COMPONENT_RECORD_IN_SNAPSHOT` pending a fresh HSAR inventory.


## 4. Identity crosswalk

The identity crosswalk explicitly covers all 28 HSO catalog plugin_key values.

| Mapping status | Count | Interpretation |
|---|---:|---|
| MATCHED_SOURCE_AND_COMPONENT | 3 | EWO, Vibe Coding Mentor and Multifunctional Fullstack have an HSAR component row and private GitHub source commit read-back |
| MATCHED_PRIMARY_COMPONENT | 1 | HSAR parent identity maps to HSAR Component 1; package/source/version blockers remain |
| MATCHED_COMPONENT_METADATA_ONLY | 1 | ESRO maps to HSAR Component 62, but canonical child source lineage remains unresolved |
| SPECIALIST_CONTRACT_ROLE_ONLY | 6 | The six HSAR forensic spearheads appear in the consumer contract but have no matching top-level component row in this snapshot |
| NO_COMPONENT_RECORD_IN_SNAPSHOT | 16 | No exact HSAR component record was identified in the current 83-row snapshot |
| LEGACY_REDIRECT_NO_ACTIVE_COMPONENT | 1 | A.S.F.R.E.E Legacy remains a compatibility redirect, not a separate active owner |

The 16 unmatched identities and six contract-only spearhead roles are not discarded, rejected or classified as useless. They remain explicit crosswalk findings with stable plugin IDs and preserved source/capability metadata. The next action is to determine whether each is intentionally outside HSAR's component scope, represented under another canonical component ID, or requires a new evidence-backed registry record.

The crosswalk is stored at catalog/asc-hsar-identity-crosswalk.json. No fuzzy string matching silently promotes a similar name into an exact identity match.

## 5. Source lineage and version reconciliation

### 5.1 HSAR 0.6.8 is the principal P0 blocker

The 3 December HSAR working directive reports:

- Plugin Creator package version 0.6.8.
- Release ID pluginrel_6b10bdef60a481918a1444d79dfed51d.
- 173 observed package file entries.
- Canonical Git source repository: not established.
- Exact release-producing source commit: not established.
- Source tree digest: not computed.
- Exact 173-path inventory and per-file hashes: not exported/reconciled.
- Archive SHA-256: not computed.
- Dependency lock digest: not reconciled.
- License/rights: not assessed.
- Source/package parity: not comparable.

Current HSO/HSAR metadata disagrees:

| Location | Version / inventory | State |
|---|---|---|
| HSAR 0.6.8 working directive | 0.6.8 / 173 entries | Reported package-release read-back; source and artifact lineage blocked |
| HSO catalog/plugins.json | 0.6.1 | Stale package snapshot |
| HSO catalog/distribution-registry.json | 0.6.1 | Stale distribution snapshot |
| HSO catalog/plugin-descriptor-registry.json | 0.6.7 / 100 observed entries | Stale version and inventory snapshot |
| HSAR Component Registry, parent record 1 | 0.6.7 | Notion projection |
| HSAR Analytics Orchestrator, component 42 | 0.6.3 | Component-level package observation |
| HSAR Source Lineage, component 46 | 0.6.2 | Subskill-level package observation |
| HSAR analytics runtime README | 0.6.6 | Internal documentation version |

The 173 minus 100 equals 73 difference is an inventory discrepancy, not proof of 73 missing or extra source files. Exact package and source paths must be exported and compared before a parity verdict is possible.

The recorded local analytics expansion evidence is tied to package 0.6.7, base 0.6.6 and a local compatibility harness. It is not transferable to 0.6.8. Analytics acceptance cases DA-001 through DA-020 are reported NOT_RUN. No live HSAR host invocation is evidenced. The HSO analytics route must remain fail-closed.

### 5.2 Private source repositories found outside the HSO source index

GitHub metadata and exact commit reads were performed for three private repositories:

| Repository | Verified exact commit | HSAR record | HSO reconciliation gap |
|---|---|---|---|
| executive-workday-orchestrator | 388e59d58a96096effb4999c019e92b3c38539ed | Component 17 | No matching source_repository_id/repository record in HSO source registry |
| vibe-coding-mentor | 84214752bb298002b96f9ff1c60e16b7a09e99d7 | Component 32 | Existing private source record must be reconciled with plugin catalog and crosswalk |
| multifunctional-fullstack-developer-orchestrator | 28aae5b621bb7aa70965e5aff5f9efb1817ebeb0 | Component 63 | HSO catalog still says pending_repository and source_repository_id is absent |

These reads establish repository visibility, default branch and existence of the named commit. They do not prove package/archive byte parity, rights clearance, host indexing or live invocation. The metadata is preserved in evidence/asc-g1/private-repository-readback-2026-12-07.json. Do not silently rewrite the HSO catalog from this snapshot. Create a separately reviewed source reconciliation packet and verify package/source inventory first.

### 5.3 Descriptor and catalog identity drift

The descriptor registry records audit date 30 November 2026 and an HSO baseline revision of 28 November with 26 registered identities and two pending. HSO catalog/plugins.json now contains 28 identities. The union count is also 28, but the exact identity sets differ:

- HSO catalog identity missing from the descriptor registry: external-security-research-orchestrator.
- Descriptor identity absent from the HSO catalog: hso-rea-defense-orchestrator (the descriptor records it as proposed/not registered).
- Exact Plugin Creator ID mismatches among common keys: none observed in this snapshot.

These two identities must not be merged or aliased based on naming similarity. ESRO has its own current HSO catalog identity; REA Defense remains a separate pending proposal until its canonical identity, source, owner, rights and approval are reconciled. No registration or deletion is authorized by this report.

Even where the descriptor union has the same total, registered and pending are different states. A pending descriptor is not an accepted source registration, distributable package or host capability. ASC-G1 compares exact plugin keys and Plugin Creator IDs without promoting pending entries.

## 6. Capability identity versus runtime availability

The capability registry and route table describe different things:

- Plugin catalog: identity and declared ownership.
- HSAR component: anatomy, responsibility and source/evidence references.
- Capability registry: a specific operation implemented by a named adapter.
- Route: a task type's primary owner, bounded specialists and required capability IDs.
- Host receipt: proof that the specific operation was invoked in a named host and scope.

The current runtime capability registry contains four entries. The one plugin-specific operation is the exact SKILL ANALYZER Remote MCP capability. ASC-G1 classifies it as REGISTERED_STATIC_ONLY: G1 does not run a live probe, and the P0 live invocation job was skipped in the observed CI baseline.

Generic plugin.skill.invoke is not registered. The exact HSAR Data Analytics Remote MCP capability plugin.skill.invoke.remote-mcp.hsar-data-analytics and exact Fullstack engineering capability plugin.skill.invoke.fullstack-it-ai-engineering are not registered. Existing declarative routes referring to those IDs remain capability gaps.

This output is not a host-readiness test. G2 must separately establish host activation, source/version pin, authentication, permission scope, live invocation and host-native receipt. Only HACP may later authorize dispatch under its exact Action Contract and GOV-01 approval boundary.

## 7. Implementation

The read-only implementation is tools/asc_g1_reconcile.py. It:

1. Reads the exact HSO catalog, repository registry, descriptor registry, capability registry, route policy and execution policy.
2. Reads the dated HSAR component export, 0.6.8 release directive, private-source commit read-back and explicit identity crosswalk.
3. Verifies the Git blob SHA of every HSO file pinned in the active source baseline manifest (the immutable 7 December historical snapshot or the separate 22 December candidate-branch snapshot).
4. Rejects duplicate plugin, repository, component, capability or crosswalk identities, incomplete pagination, missing component references and incomplete crosswalk coverage.
5. Computes input SHA-256 digests and per-plugin source/version/descriptor/HSAR/route dispositions.
6. Reports each route capability as registered-static, disabled, test-only or not registered.
7. Emits a schema-validated report without invoking specialist adapters or writing to source repositories or Notion.

Run:

    python -m pip install -r requirements-test.txt
    python tools/asc_g1_reconcile.py --output /tmp/asc-g1-reconciliation.json
    python -m unittest tests.test_asc_g1_reconcile -v

The output is preserved by HSO CI as /tmp/hso-asc-g1-reconciliation.json with the existing ASC plan and HSO sandbox receipts.

A valid report may still contain blockers. CI success means that reconciliation was reproduced and contracts/tests passed; it does not mean ASC-G1 acceptance passed.

## 8. G1 exit criteria and remaining work packages

| Work package | Required closure evidence | Current state |
|---|---|---|
| G1-WP-01 — HSAR source/release/inventory binding | Canonical source URL/owner, exact commit, 173 paths, file SHA-256, archive SHA-256, dependencies and rights record | BLOCKED |
| G1-WP-02 — Package/catalog/descriptor version reconciliation | Exact-ID package read-back, source manifest and descriptor parity by plugin key/version/release | IN_PROGRESS_WITH_BLOCKERS |
| G1-WP-03 — HSO↔HSAR identity crosswalk | Every HSO identity has an explicit exact match, contract-only relationship or no-row disposition with owner/next action | BASELINE_RECONCILED; ACCEPTANCE REVIEW REQUIRED |
| G1-WP-04 — Capability/route identity reconciliation | Every routed task has exact operation ID, adapter, source/host/permission scope and explicit missing capability state | IN_PROGRESS_WITH_BLOCKERS |
| G1-WP-05 — Independent reconciliation review | Independent review of source baseline, crosswalk, discrepancy register, negative tests and report read-back | NOT_RUN |

ASC-G1 is not accepted until WP-01 and material identity/version/source blockers are closed or assigned an explicit, evidence-backed disposition with the responsible owner and residual risk. A missing source is not solved by changing a status string.

## 9. Non-promotion and ZERO WASTE guarantees

This gate never:

- enables a runtime capability;
- marks a host adapter READY;
- asserts a specialist was invoked;
- promotes a candidate or pending identity to verified;
- rewrites HSO plugin, source, descriptor or distribution registries;
- changes package versions to make them appear aligned;
- grants approval or changes GOV-01 authority;
- updates Notion, commits a child repository change or deploys a service.

A missing or contradictory record remains discoverable and retained. The resolution path is decomposition, source recovery, provenance reconciliation, controlled recomposition and fresh verification. No capability is discarded merely because its present identity or execution path is incomplete.

**Current disposition: ASC-G1 RECONCILED WITH BLOCKERS / NOT ACCEPTED.** Proceeding to G2 before resolving source and identity blockers would only automate stale assumptions faster.
