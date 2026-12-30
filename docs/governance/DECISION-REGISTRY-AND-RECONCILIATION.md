# HSO Governance Knowledge & Decision Intelligence — Decision Registry Contract

**Version:** 0.1.0  
**Status:** Initial implementation proposal; registry and read-only reconciler are under review.  
**Owner boundary:** HSO ecosystem governance and cross-repository source reconciliation.

## 1. Purpose

This registry connects HSMART architectural ADRs and HSO governance decisions while preserving each source's ownership. It does not merge authority or permit one repository to overwrite the other's decisions.

The versioned HSO cross-ecosystem index is docs/governance/decision-registry.json. HSMART remains canonical for HSMART ADR content. HSO control-plane records remain governed by the HSO decision process; the initial HSO entries are snapshots of the existing HSO Decision & Change Log, not newly invented decisions.

## 2. Source-of-truth boundaries

| Data | Canonical authority | Reconciliation behavior |
|---|---|---|
| HSMART ADR detailed content and approvals | HSMART repository | Compare decision index with detailed ADR and approval record |
| HSMART ADR index | HSMART docs/architecture/DECISION-LOG.md | Check every expected ADR ID, title and status |
| HSO governance decision records | Approved HSO control-plane governance records | Preserve source page link, status, rationale and change history |
| HSO cross-system index | HSO docs/governance/decision-registry.json | Stable ID and source pointer validation; do not override approvals |
| Notion registries | Review/navigation and operational control surfaces | No claim of automated Notion write-back in this version |

A Notion row or index snapshot is not evidence of implementation success. A detailed ADR approval is not proof that its implementation passed acceptance.

## 3. Stable identifiers

- TERM_ID: canonical SDGDS terminology.
- ADR_ID: HSMART architectural decision identity.
- RESULT_ID: expected/observed outcome record.
- DISPUTE_ID: internal dispute case.
- ACTION_ID: HACP-controlled execution/action.
- EVIDENCE_ID: evidence locator and digest.
- RECONCILIATION_ID: one exact-source reconciliation run.
- HSO-DC-NNNN: HSO governance decision snapshot identity.

Notion auto-increment IDs are local row identifiers only. They are not cross-system stable identities.

## 4. Reconciliation behavior

The GitHub Actions workflow checks out the exact HSO revision and clones the public HSMART main read-only. The reconciler:

1. Parses the HSMART decision index.
2. Validates unique and complete ADR IDs against the HSO index.
3. Compares index titles and statuses with the versioned HSO record metadata.
4. Reads ADR-011 v1.2.0 and verifies its acceptance statement, version and explicit GOV-01 approval record.
5. Emits source commit SHAs, Git blob SHAs, SHA-256 digests, findings and a JSON/Markdown report.
6. Fails the GitHub check on DRIFT, CONFLICT or MISSING_SOURCE. It does not automatically repair source records.

The workflow runs on relevant HSO pushes/PRs, daily schedule and manual dispatch. Since HSMART is public, the clone requires no cross-repository write token. The workflow has contents: read only and has no approval, merge, deployment or Notion write permission.

## 5. ADR-011 initial reconciliation

The manual baseline as of 2 December 2026 found one confirmed drift:
- HSMART DECISION-LOG.md says “Recommended baseline; formal acceptance pending”.
- HSMART detailed ADR-011 v1.2.0 says “ACCEPTED BY GOV-01 — INTERNAL TECHNICAL BASELINE” on 22 November 2026, approval record HSMART-GOV-DEC-2026-11-22-002.

ADR-011 is accepted for the internal KM1 stack direction only. Provider/procurement choices, KM1 exit acceptance, production readiness, paid services and resource provisioning remain separate decisions and gates.

A documentation correction is proposed in HSMART PR #40. The reconciler must continue to report DRIFT until the HSMART correction is merged and read back from a new exact main SHA.

## 6. Status meanings

- MATCH: source index, detailed evidence and registry metadata agree at the observed revisions.
- DRIFT: status, title, version or indexed metadata differs.
- CONFLICT: two authoritative detailed sources contradict one another or approval evidence conflicts.
- MISSING_SOURCE: required source or registered ID is absent.
- BLOCKED: permission, source retrieval or configuration prevents a complete read.
- FAILED: validator or reconciler cannot safely complete.

Only MATCH closes the reconciliation gate. A manual observation is not an automated workflow receipt.

## 7. Limits and next integrations

This implementation reconciles the two GitHub repositories and the versioned HSO registry. It does not yet read or write the Notion databases through an API, because no Notion integration token or permission proof has been configured in the repository environment. The Notion ADR, Outcome, Dispute and Reconciliation ledgers remain operational review surfaces. A later Notion sync needs a separately scoped integration, read-back validation, stable-ID upserts, idempotency, rate-limit handling and a fail-closed write gate.

The reconciler is read-only. It never changes approval status, creates an approval receipt, resolves a dispute, updates an ADR, merges a PR, deploys infrastructure, changes credentials or expands HACP autonomy.


## 5.1 ADR-012 source-index reconciliation — 30 December 2026

The current HSMART `main` decision index at commit `44a87562ae071fdbd419669ba05bcaa45df34c82` includes:

- ADR ID: `ADR-012`
- Title: `HSMART–HSO Smart Context Orchestrator Recovery Protocol (HSCORP)`
- Source status: `PROPOSED — pending GOV-01 acceptance; draft implementation only`
- Source path: `docs/architecture/DECISION-LOG.md`
- Source Git blob: `d47512803e8943aa372c3bb2d908d5382ae0c5d5`

The HSO cross-registry now indexes ADR-012 with `expected_status=PROPOSED`, `status_authority=HSMART_DECISION_LOG_SUMMARY` and `source_version=SUMMARY_ONLY`. This is an index-coverage correction only. It does not create a detailed ADR, ratify HSCORP, approve implementation or change HSMART's source status.

The reconciler must continue to fail closed if a future HSMART source ADR appears without a corresponding cross-registry row. Tests cover both the matching PROPOSED record and the unregistered-source negative case.

