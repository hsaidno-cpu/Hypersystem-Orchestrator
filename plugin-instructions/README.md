# Plugin Instruction Vault

This directory stores every plugin instruction set in an isolated boundary. It is a mirror/inspection layer, **not a merger of plugin ownership**.

## Structure

- Each plugin has its own child directory. A bundle never mixes instructions from other plugins.
- INSTRUCTIONS-BUNDLE.md contains the complete skill instructions retrieved from the installed plugin skill registry at the recorded snapshot date.
- Canonical source-backed plugins are represented by source pointers to the exact submodule/commit, not by copied instructions.
- Verified private child repositories use a canonical private source pointer with an immutable commit and package-parity evidence. Their contents remain private and are never copied into the public parent.
- A legacy compatibility plugin is stored only as a redirect snapshot and points to its canonical plugin.

## Source authority

| Source class | Authority | How to update |
|---|---|---|
| OFFICIAL_SOURCE_SUBMODULE | Child repository pinned to exact commit | Review child source, then update parent submodule SHA |
| RUNTIME_INSTRUCTION_SNAPSHOT | Snapshot of the currently installed skill package; not a release/source authority | Re-capture complete skill files and compare per-skill digests |
| CANDIDATE_INCOMPLETE | Repository exists but is not a complete/verified package | Do not treat as official source until provenance, manifest and content pass |
| LEGACY_REDIRECT | Migration/redirect only | Never develop as a second canonical product |
| NOT_IDENTIFIED | No verified repository source found | Keep snapshot separated and record the gap |
| MIRROR | A copy of another source repository | Never treat as canonical; preserve upstream URL and commit |

## Why snapshots live here

The ecosystem owner requested the complete instructions to be visible from the parent repository while keeping each plugin independently maintainable. Snapshots provide centralized inspection, search and documentation without changing source ownership.

## Non-negotiable rules

1. Do not edit a snapshot and call it a plugin source update. Edit the canonical plugin repository first.
2. Record plugin key, skill URI, source repository, commit/version, capture date, license/provenance, content digest and snapshot status.
3. If a canonical source repository later appears, compare it with the runtime snapshot, reconcile drift, then declare the repository source authoritative.
4. Keep each plugin's license and access boundary. The parent Apache-2.0 license does not override a child plugin license or grant permission to redistribute private content.
5. Do not publish private plugin material in this public parent repository without explicit authorization.
6. A snapshot does not prove ChatGPT host activation, tool execution, runtime behavior or release readiness.

## Synchronization pipeline

DISCOVER → IDENTIFY → CLASSIFY → VERIFY MANIFEST/LICENSE/VERSION/COMMIT → CAPTURE → DIFF → UPDATE SNAPSHOT POINTER → CONTRACT TEST → HOST TEST → RUNTIME TEST

- Source repository unavailable: retain RUNTIME_INSTRUCTION_SNAPSHOT, never invent a repository.
- Verified private source: set source_state to private_repository_source, record the private repository ID and pinned commit, compare the exact package files, and keep distribution private_source_restricted while license rights remain unassessed.
- Source license unknown: preserve the source link, label license NOT_DECLARED_OR_NOT_FOUND, and do not silently relicense the copied content.
- Private source: keep private, or require explicit approval before public mirroring.
- Version conflict: compare semantic version, source authority, changelog, compatibility and tests. Select the highest verified compatible version. A requested target version can be recorded separately from a released/source-verified version.
- Version bump with no source or tests: mark TARGET_SELECTED_SOURCE_SYNC_PENDING, not RELEASED.

## Parent repository ownership boundary

The parent owns only the catalog, routing matrix, contracts, governance, integration compatibility and snapshot index. Child plugin repositories keep their own package implementation, internal architecture and version/release lifecycle.


## Video Explainer version exception

Video Explainer's current Plugin Creator release is 4.1.12; the public GitHub source submodule is pinned at 4.1.9 and marked as lagging. A 16-skill instruction-only snapshot from the exact current Plugin Creator release is stored in its dedicated plugin folder. This is not a complete package mirror.

## Private package pointer policy

For USER/PRIVATE Plugin Creator packages without a canonical Git source, the public parent may store a source pointer and concise skill metadata only. Keep full private instructions in the private package. Do not publish private instruction files, assets or support files to this repository without a separate publication decision and rights review.


## New private pointer — 2026-11-30

- **Multifunctional Fullstack Developer Orchestrator** — Plugin Creator USER/PRIVATE v0.1.0, nineteen packaged skills (one master plus eighteen specialists), release `pluginrel_6b0d6893f6708191aba0f770cade7f68`.
- Pointer: `plugin-instructions/multifunctional-fullstack-developer-orchestrator/PRIVATE-PACKAGE-REFERENCE.md`.
- Canonical child Git repository is not identified. Private instruction bodies remain in Plugin Creator and are not copied into this public repository. HSO route is declarative and blocked until a verified host adapter/capability exists.


## New private pointer — 2026-12-18

- **Interactive Engineering Workspace Orchestrator (IEWO)** — Plugin Creator USER/PRIVATE v0.1.0; six packaged skills and three JSON schemas. Plugin Creator ID: `plugins_6b24d1d46888819187a9b80018af08db`; release: `splugrel_6b24d1d70be48191932c6c2f2c41cb0c`.
- Pointer: `plugin-instructions/interactive-engineering-workspace-orchestrator/PRIVATE-PACKAGE-REFERENCE.md`.
- Integration contract: `docs/INTERACTIVE-ENGINEERING-WORKSPACE-ORCHESTRATOR.md`.
- Full private skill bodies and support files remain in Plugin Creator and are not copied into this public parent repository. No canonical child Git repository has been identified.
- HSO route/capability is not registered; dispatch remains `BLOCKED_CAPABILITY`. This pointer does not make the package executable or active.



## New private pointer — 2026-12-29

- **Pemandu Pembuatan Motion Graphic Vertikal (9:16)** — Plugin Creator USER/PRIVATE v1.0.0; nine packaged skills and nine supporting reference modules. Plugin Creator ID: `plugins_6b33aad63dbc8191bec4fdf5871de760`; release: `splugrel_6b33aad8e63481919760f4cd5b886105`.
- Pointer: `plugin-instructions/pemandu-motion-graphic-vertikal/SOURCE-POINTER.md`.
- Integration contract: `docs/PEMANDU-MOTION-GRAPHIC-VERTIKAL-HSO-INTEGRATION.md`.
- Archive SHA-256: `6c3f8f0fdf855ec338877c274aaa3e4ee954e6933073a471099003124ab50c70`. Full private skill bodies, references and package assets remain in the private Plugin Creator release; HSO stores concise metadata only. No canonical child Git repository has been identified.
- Catalog proposal is `pending_repository`; distribution is `snapshot_only`, runtime dispatch is `NOT_CONFIGURED`, and host invocation is not verified. This pointer does not make the package installable or active.
