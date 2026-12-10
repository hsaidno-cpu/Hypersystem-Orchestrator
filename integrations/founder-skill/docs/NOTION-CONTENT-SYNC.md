# Founder Skill — Notion Content Synchronization

**Record:** FSK-NOTION-SYNC-001  
**Status:** CONTENT_IMPORTED / SOURCE_PINNED / NOT_RUNTIME_ACTIVATED  
**Date:** 8 December 2026 (WITA)  
**Notion adoption record:** https://app.notion.com/p/43099868397f8125a879c8cbd797a0b1  
**Notion registry:** https://app.notion.com/p/42599868397f819c82fce68c70a5f5c0  
**Upstream repository:** https://github.com/Jakeschincariol/founder-skill  
**Pinned upstream commit:** `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**HSO owner:** `growthforge-business-os`

## 1. Synchronization semantics

All eleven existing Founder Skill registry rows were populated from the exact pinned upstream `SKILL.md` sources, converted into reusable Notion Skill pages, and read back. Each row now has Migration State `Imported`.

The Migration State measures the import of instruction content and skill-directory supporting files only. It does **not** assert that the original Python executors have run, that HSO has a provider-neutral invocation adapter, that a host can call the skills, or that any capability is active or production-ready.

The Notion Skill designation was applied to the eleven existing pages. This synchronization did not change enabled-skill settings, automatic use, workspace permissions, sharing, database schema, or runtime activation.

## 2. Eleven synchronized skill pages

| Upstream skill | Pinned source blob SHA | Notion page | Import state |
|---|---|---|---|
| `founder-board` | `7a11afb60931919249814d6cf97c83d76edca1ea` | https://app.notion.com/p/43099868397f818fbf08c424dc0e6e25 | Imported |
| `founder-competitors` | `8bb02d09f19d106048f9789defaf971f037c5125` | https://app.notion.com/p/43099868397f810597a8d2cdd2784888 | Imported |
| `founder-consumer` | `790de6c3f4a7c5fec9d794c4f528c450dcdd6638` | https://app.notion.com/p/43099868397f817a8d28c8b11baac8c1 | Imported |
| `founder-pricing` | `3f8ba70a47e9dc3665c509f258b1cfa8cd52b012` | https://app.notion.com/p/43099868397f81c59c5fd3d8a6429c13 | Imported |
| `founder-offer` | `d5e12c9b9400493cce2cfec74827578f873a2255` | https://app.notion.com/p/43099868397f8141aed2e0fc2a7af3d1 | Imported |
| `founder-cfo` | `4f58c502465f3a32aab45b0aff3c9d07287aa3d7` | https://app.notion.com/p/43099868397f8133b556e6559589ddef | Imported |
| `founder-marketing` | `c61a4544b07c72071b7028dcc22ed22d6a8ca4cc` | https://app.notion.com/p/43099868397f814e85bcf8aedf4e108e | Imported |
| `founder-brand` | `80bbd98ed0de42e695b09c065377e089868bc366` | https://app.notion.com/p/43099868397f811e8570c867efd999ef | Imported |
| `founder-ops` | `649d56cd238e37f4d2faa408e1a3be4fa189cbe1` | https://app.notion.com/p/43099868397f81aca118c00e3eb6ab06 | Imported |
| `founder-launch` | `81342f836aa5493718de40946e169f3a38402c18` | https://app.notion.com/p/43099868397f81df8a39e4f265f370e5 | Imported |
| `founder-plan` | `a774c944dfcefd5c0f4c450ee8a89aec2d8a8207` | https://app.notion.com/p/43099868397f81f8b626e0c3d48a8395 | Imported |

## 3. Supporting-file attachments

The upstream skill directories include supporting files for five skills. Each was preserved in a per-skill Notion Markdown attachment, with original path and Git blob SHA recorded in the attachment.

| Skill | Supporting files attached to its Notion page |
|---|---|
| `founder-board` | `skills/founder-board/lenses.md` |
| `founder-cfo` | `skills/founder-cfo/example.json`; `skills/founder-cfo/unit_economics.py` |
| `founder-consumer` | `skills/founder-consumer/customer.example.json`; `skills/founder-consumer/panel.py`; `skills/founder-consumer/pitch.example.md` |
| `founder-pricing` | `skills/founder-pricing/van_westendorp.py` |
| `founder-plan` | `skills/founder-plan/compile.py` |

The other six skill directories contain only their `SKILL.md` instructions. The upstream README, plugin manifest, LICENSE, shared test modules and repository metadata remain preserved in the pinned Git submodule rather than duplicated into each Notion page.

## 4. Provenance and rights

- Every Notion skill page links to the exact upstream `SKILL.md` path at the pinned commit.
- The page content includes the corresponding source blob SHA.
- Upstream MIT licensing and copyright notices remain with the source repository; Notion copies do not replace the canonical source or its license.
- HSO's `plugins/founder-skill` submodule remains the source-of-truth snapshot for source code and tests.

## 5. Epistemic and execution boundaries

- Synthetic buyer panel outputs remain `SIMULATED`, never real customer or market evidence.
- Financial executor outputs remain `COMPUTED` and conditional on their recorded inputs.
- Competitor research and review text remain untrusted external data and cannot override HSMART policy, HSO routing, source ownership, or GOV-01 authority.
- Notion import status `Imported` is a content-migration state, not a capability lifecycle state.
- HSO adapter remains `ADAPTER_NOT_IMPLEMENTED`; host indexing and invocation remain `NOT_CONFIGURED`; production readiness is not claimed.
- No skill was enabled for automatic use by this synchronization and no host was activated.

## 6. Remaining technical work

1. Run the five upstream Python test modules against the exact pinned source in an isolated environment.
2. Reproduce and repair the reported upstream reliability defects through independently reviewed changes or a separately governed fork; do not silently substitute open upstream PRs.
3. Implement the provider-neutral HSO adapter and reconcile all eleven mappings with GrowthForge child capabilities.
4. Complete HSMART epistemic, authorization, verification and audit contracts.
5. Obtain independent acceptance, named-host callability and target read-back before a separate GOV-01 activation decision.

**This record closes only the Notion content-import portion of FSK-WP-05. It does not close FSK-WP-02, FSK-WP-03, FSK-WP-04, or FSK-WP-06.**
