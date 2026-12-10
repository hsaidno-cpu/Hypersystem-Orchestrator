# PRD0-WP-01 — Source Inventory Refresh

**Document ID:** HSMART-HSO-PRD0-WP01-SOURCE-001  
**Version:** 0.1.0-DRAFT  
**Prepared:** 7 December 2026 (WITA)  
**Work package:** PRD0-WP-01 — Source Inventory Refresh  
**Disposition:** PARTIAL / EVIDENCE-BOUND / NOT APPROVED  
**Parent:** HSMART-HSO-PRD0-RECON-001  
**Authority:** GOV-01 remains the only human decision authority

> This is a read-only source inventory and provenance review. It does not approve source adoption, change a submodule pin, authorize redistribution, approve implementation, or close PRD-0. A public repository is not automatically an open-source grant. A private repository grant does not automatically authorize packaging, mirroring, or redistribution.

## 1. Result

WP-01 has advanced from a partial source register to a reproducible Git-tree metadata census for a defined source set. It has **not** reached source-content completeness.

| Measure | Observed result | Interpretation |
|---|---:|---|
| Exact source snapshots enumerated | 19 | Includes pinned revisions and separate upstream HEAD snapshots for two drifted sources |
| Distinct repositories represented | 17 | Not all repositories are confirmed canonical product sources |
| Git tree blob records | 1,287 | Path, exact commit SHA, blob SHA, size, review-state marker |
| Recursive Git tree responses truncated | 0 of 19 | Metadata enumeration completed for these selected snapshots |
| Blob contents fully reviewed | Partial | Only selected high-value paths were fetched and read; remaining blobs are marked metadata-only |
| HSO direct submodules | 5 | All five gitlinks and configured URLs were read at pinned HSO main |
| HSO distribution registry | 28 entries | All 28 dependency metadata states remain `not_assessed` |
| HSAR broad source corpus | 837 blobs | Earlier scan recorded 49 retrieved, 30 analyzed, and 788 unread; this remains a separate open completeness gap |

The 1,287-row inventory is a **tree-level inventory**, not a claim that 1,287 file bodies have been read, understood, licensed, or validated. Each row explicitly labels `CONTENT_REVIEWED_SELECTED` or `METADATA_ONLY_CONTENT_NOT_READ`.

## 2. Frozen repository baselines

| Repository | Exact commit | Git tree result | Notes |
|---|---|---:|---|
| HSMART | `26bf979401499b503fc33f1dbe3247f495ad5659` | 162 entries / 131 blobs; not truncated | No `.gitmodules` and no gitlink entries at this snapshot |
| HSO | `bab0665e817487f68274cb6dc93b15be6bef9440` | 352 entries / 262 blobs; not truncated | Five direct submodules; parent source baseline |

HSMART's absence of a `.gitmodules` file and gitlink entries means no Git-submodule child sources are declared in that exact tree. It does **not** establish that every external reference, hosted dependency, data source, or upstream artifact has been found.

HSO's `catalog/repositories.json` blob `7407548df8573016e215a70ab6f1c636d5611b13` carries `last_inventory_date: 2026-11-27` and identifies HSO baseline `99f715f0868248dce40b0f499cad1ab74f4c0896`. A compare against HSO main `bab0665e817487f68274cb6dc93b15be6bef9440` returned 58 commits ahead, 0 behind. The repository registry's parent-baseline field is therefore stale and requires a reviewed inventory refresh. This is not permission to rewrite the registry or adopt any child pin automatically.

## 3. HSO direct submodule reconciliation

The exact `.gitmodules` blob is `f6d5028c50444c831c00f00523f722324dd69ea9`. The five configured submodules and tree gitlinks agree on path and commit:

| Submodule path | Canonical repository | Exact pinned commit | Current main relation | Initial source/rights finding |
|---|---|---|---|---|
| `plugins/anatomi-prompt-strategis` | `hsaidno-cpu/anatomi-prompt-strategis` | `06b46b88ed7eddc437792fae715f255cbe4eb13d` | Pin equals main | Private source; no root LICENSE/NOTICE found; package.json says `private: true`; Bun lock exists |
| `plugins/asfree` | `hsaidno-cpu/A.S.F.R.E.E` | `f814cff8e800136a6e3a1f664b41085076f19ac8` | Main is 1 commit ahead: `e71d367a0ba837ae5eeaed0323d58ca70c4bcdb0` | PolyForm Noncommercial 1.0.0; NOTICE reserves project branding and says third-party commercial use requires separate permission |
| `plugins/skill-analyzer` | `hsaidno-cpu/skill-analyzer` | `c469af7977c9bf6dcb3f5ab7b085a6de20d87004` | Pin equals main | Public repo; no root LICENSE found; Python requirements use version ranges; no lockfile found |
| `plugins/skill-developer-orchestrator` | `promkespkmbinuang-coder/SPDO` | `9d3c4bc09179ff857df4f3819be83e1847571add` | Pin equals main | Apache-2.0 LICENSE; static skill package; acceptance cases are specifications, not executed test evidence |
| `plugins/video-explainer-promkes` | `promkespkmbinuang-coder/VIDEO-ANIMATION-EXPLAINER-PROMKES-PROMPT-CREATOR` | `f8f8c0f29ff9d851fa75eba764978c24bdd79416` | Pin equals main | Public repo; no root LICENSE found; README says production/public release HOLD; source 4.1.9 trails platform package 4.1.12 |

### 3.1 Source version and release drift

The HSO package version matrix blob `8361bb50bb23395a55709a01c44ed578f9524524` differentiates Plugin Creator release version, Git source version, internal skill header, product label, and parent submodule SHA. These are distinct version planes and must not be collapsed.

- Video Explainer: Git source 4.1.9 versus platform package 4.1.12. Distribution is `blocked`; no package artifact, license clearance, dependency assessment, or host acceptance is evidenced.
- SPDO: package and Git version both 0.1.0, but the version matrix records master SKILL.md content drift between the platform release and Git source. Its acceptance-cases file explicitly says it contains test-case specifications, not evidence that tests were run.
- A.S.F.R.E.E: parent pin is one commit behind upstream main. The additional upstream commit introduces PRE host-adoption workflow/profile and validation changes. It remains unadopted pending exact-diff review.
- PRE shared-roadmap DNA: parent source pin `98008cdf3e082fd4cc8de03e51b2863fbae8cf11` is two commits behind current main `c70f6da200fb71a5faddb8cd93d6a9084281e63c`. The two-commit delta changes 13 files, including release publish/verify workflows, source CI, release build/verify scripts, manifest/schema and tests. It remains unadopted pending review.

## 4. License, rights and redistribution inventory

| Source | Observed license/rights evidence | WP-01 handling |
|---|---|---|
| HSMART | Root Apache License 2.0 | License identified for HSMART repository materials, subject to third-party content checks |
| HSO | Root Apache License 2.0 | Parent license does not automatically flow into submodule contents |
| SPDO | Root Apache License 2.0 | Source license identified; package and host acceptance still separate |
| A.S.F.R.E.E | PolyForm Noncommercial 1.0.0 plus NOTICE | Commercial distribution must not be inferred; preserve required notices and separate branding/third-party permissions |
| Anatomi Prompt Strategis | No root LICENSE/NOTICE found in pinned tree | Private-only boundary; no inherited Apache grant |
| SKILL ANALYZER | No root LICENSE found in pinned tree | Rights unresolved; do not redistribute or package as cleared |
| Video Explainer Promkes | No root LICENSE found in pinned tree | Public visibility is not a license; production README says public release HOLD |
| Vibe Coding Mentor | No LICENSE; `RIGHTS-AND-PROVENANCE.md` says NOT_ASSESSED / UNASSIGNED | Private use only; no public mirror/distribution until separate rights decision |
| PRE shared-roadmap DNA | No LICENSE found at pin or current main | Private source; distribution rights not assessed |
| Fullstack Developer Orchestrator | No LICENSE found at exact pinned source | Private skills-only source; do not infer public redistribution rights |
| HSO Obsidian Knowledge Bridge | No LICENSE found in current two-blob baseline | Private baseline; local acceptance pending |
| Executive Workday Orchestrator candidate repo | Interim `NO LICENSE GRANTED — ALL RIGHTS RESERVED` notice | Do not copy, modify or distribute; third-party source material rights also unresolved |
| AutoClaw/OpenClaw/Browser bridge repos | No license file found in the one-blob snapshots | Not accepted into source registry; preserve as unassessed private/public-source candidates |
| Photo-Fixer and PVEE candidates | Apache LICENSE files found | Candidate license evidence only; not evidence of implementation, integration or release eligibility |

No legal conclusion is made about rights not expressly evidenced. A missing LICENSE is **unknown/ungranted in this audit**, not a reason to delete or discard the source. Preserve it in its current rights boundary, quarantine for public distribution, and seek a source-owner/license decision before reuse outside the permitted scope.

## 5. Dependency, lockfile and manifest coverage

| Repository/package | Files or evidence inspected | Finding |
|---|---|---|
| HSMART | `requirements-app.txt`, `requirements-dev.txt`, `pyproject.toml` | Direct Python pins are present; pyproject is pytest configuration only. No package lockfile was found in the audited tree. |
| HSO Mission Control | `apps/mission-control/package.json` | Direct package versions are specified and package is private; no npm/pnpm/yarn lockfile found in current HSO tree. |
| HSO tests | `requirements-test.txt` | JSON Schema assurance dependencies pinned with exact versions. This is not a lock for all HSO runtime and Mission Control dependencies. |
| Anatomi Prompt Strategis | `package.json`, `bun.lock` | Package marked private; Bun lock present. Full transitive license/provenance scan not yet performed. |
| SKILL ANALYZER | `requirements-cloud.txt`, `requirements-dev-cloud.txt`, `requirements-dev.txt` | Python version ranges rather than exact pins; no lockfile found. |
| Video Explainer | `requirements-dev.txt`, MCG manifest example/schema, production manifest | Python version ranges; schema/manifest artifacts exist; no dependency lockfile found. Production manifest document title says V4.1.6 while README says V4.1.9, requiring version-lineage reconciliation. |
| SPDO, VCM, PRE DNA, Fullstack | README, package pointers/manifests where present | Primarily skill/documentation packages. Do not invent runtime dependency manifests where none were found. |
| EWO nested GitHub connector | nested `package.json` | Direct versions present, but no nested package lock was found in the inspected repository tree. Root rights notice is restrictive. |

Most importantly, the HSO distribution registry blob `ae07f84159e6794d459dca3d5763398399d1d376` marks dependency metadata as `not_assessed` for **all 28 distribution records**. Presence of a package.json, requirements file, Bun lock, or schema is not the same as a completed transitive dependency inventory, SBOM, vulnerability scan, license compatibility review, or reproducible build.

## 6. Repository discovery beyond direct submodules

The HSO source register is not the entire ecosystem source universe. The current authenticated owner repository list returned 18 repositories under `hsaidno-cpu`; two additional public repositories appear in the HSO submodule configuration under `promkespkmbinuang-coder`. The inventory also inspected selected non-submodule sources and candidates:

- **Vibe Coding Mentor**: canonical private Git source is known and HSO pointer claims 18/18 file parity against the private Plugin Creator release; the rights file remains NOT_ASSESSED / UNASSIGNED and public distribution is prohibited pending a separate decision.
- **PRE shared-roadmap DNA**: canonical private source pin is known; pin drift is recorded above.
- **Fullstack Developer Orchestrator**: an exact private Git source pin exists in `catalog/fullstack-plugin-source-pin.json`, with skill SHA-256 values. However `catalog/plugins.json` does not map the plugin to a `source_repository_id`, while HSO's private package reference says the canonical standalone source was not identified and source/package parity was not verified. Treat this as a source-authority/registry conflict, not an invitation to infer canonical status.
- **Executive Workday Orchestrator**: a same-name private Git repository exists, but HSO's `SOURCE-POINTER.md` says no canonical child Git repository has been designated and the private Plugin Creator release is the package authority. The Git repository is therefore a candidate source, not canonical source evidence.
- **Photo-Fixer**: candidate repository is only two blobs at current main (LICENSE and a 13-byte README); no implementation evidence in this snapshot.
- **PVEE candidate**: candidate repo has LICENSE and README, but it is not an integrated HSO submodule.
- **Obsidian Knowledge Bridge**: only two blobs in current baseline; registry status remains implementation baseline pending acceptance.
- **AutoClaw, OpenClaw and Browser Automation bridges**: three owner repositories exist but are not represented as accepted sources in the HSO repository register. Their current one-blob trees do not establish deployable implementation, license or host acceptance.
- **Empty repository and unrelated repositories**: the accessible owner list also includes an empty repository and other repositories not shown as HSO canonical sources. They are recorded as discovery candidates/out-of-scope until an explicit authority relationship is established.

Catalog records with a missing `source_repository_id` or a pointer-only / instruction-snapshot source must remain unresolved; do not map a same-name repository without an authoritative source decision. The HSO distribution registry's 28 plugin identities remain distinct from installable packages.

## 7. Exact inventory artifact

The machine-readable metadata census is:

- [PRD0-WP-01 Blob Inventory CSV](PRD0-WP-01-BLOB-INVENTORY.csv)
- 1,287 rows with snapshot ID, repository, relationship, exact commit SHA, path, blob SHA, size, and content review state.
- 19 exact snapshot trees fetched; all returned `truncated: false`.
- 17 distinct repository identities represented; A.S.F.R.E.E and PRE each have both the HSO-pinned snapshot and a separate current-main snapshot to make drift visible.

The CSV is a metadata inventory. It deliberately does not mark uninspected file contents as read or reviewed.

## 8. Open gaps and blockers

1. **Full blob-content review remains incomplete.** 1,287 blobs have been enumerated, but only selected files were fetched and read. Content review needs a controlled batch order: licenses/notices and rights declarations first, then manifests/descriptors, dependency and lockfiles, source entrypoints, runtime/configuration, tests, workflow evidence, and remaining documentation/assets.
2. **HSAR corpus remains incomplete.** The earlier 837-blob scan records 49 retrieved, 30 analyzed, and 788 unread. This remains an explicit WP-01 blocker; the new CSV does not silently close or replace that separate scan.
3. **Source registry needs reconciliation.** Its inventory date is 27 November and HSO baseline is 58 commits behind current main. Refresh only after the source/owner/authority mapping is reviewed.
4. **Two source pins are stale.** A.S.F.R.E.E (+1 commit) and PRE DNA (+2 commits) need exact-diff impact review. Do not update parent gitlinks automatically.
5. **Rights are unresolved for multiple sources.** Missing license files, private-only boundaries, PolyForm Noncommercial conditions, and EWO's all-rights-reserved notice block redistribution eligibility.
6. **Dependency lineage is incomplete.** All 28 distribution entries remain `not_assessed` for dependency metadata. A manifest or direct dependency list alone is insufficient.
7. **Plugin identity-to-source mapping remains incomplete or contradictory.** In particular Fullstack, EWO, multiple snapshot-only catalog entries, and unregistered bridge repositories require authoritative source-owner reconciliation.
8. **Package and source version planes conflict.** Video source/package mismatch, SPDO content parity drift, and the V4.1.6/V4.1.9 Video manifest/README discrepancy must be retained as separate findings until resolved.

## 9. WP-01 disposition

**WP-01 = PARTIAL / NOT PASS. PRD-0 = OPEN / NOT APPROVED / NOT CLOSABLE.**

Completed in this pass:
- exact HSMART/HSO main tree metadata census;
- direct HSO submodule path/URL/pin reconciliation;
- selected child/private/candidate source tree enumeration;
- selected LICENSE, NOTICE, rights, dependency, package manifest, and version evidence review;
- exact stale-pin and parent-registry drift detection;
- machine-readable 1,287-row blob inventory committed to the PRD-0 draft branch.

Not completed:
- content review of every enumerated blob;
- complete HSAR 837-blob corpus review (788 remain unread);
- comprehensive third-party/transitive dependency and license scan;
- final source-owner/authority resolution for all 28 plugin identities;
- rights decisions and redistribution permissions;
- approval to change any source pin or distribution status;
- source completeness attestation.

### Next bounded WP-01 work

Continue read-only in batches, beginning with the 788 unread HSAR records and any remaining source blobs classified as metadata-only. For every batch, retain the exact snapshot SHA, blob SHA, source authority, retrieval state, license/rights classification, dependency lineage, and reviewer disposition. Escalate only explicit source-authority or rights decisions to GOV-01. A pin refresh must be proposed separately with exact diff, tests, and approval packet.

## 10. Governance boundary

This report and its CSV are documentation artifacts on the existing draft PR #100 branch. They do not update HSO main, HSMART main, any child submodule pointer, deployment state, credentials, policies, or autonomous execution permissions. PR #100 remains draft and unmerged. PR #99 parent PRD remains draft and unmerged. No PRD-0 PASS, closure, or product acceptance is claimed.
