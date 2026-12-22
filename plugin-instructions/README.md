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


## New private pointer — 2026-12-12

- **Hook Creator Studio** — Plugin Creator USER/PRIVATE v0.1.0, three packaged skills (21-type generation, optimization and experimentation), release `splugrel_6b1d3b7507ec81918ea4e1deae4bbdac`.
- Pointer: `plugin-instructions/hook-creator-studio/SOURCE-POINTER.md`.
- Canonical child Git source is not identified. HSO stores package identity/version/release and concise skill metadata only; private instruction/reference bodies are not copied into this public parent.
- HSO catalog/pointer does not create a host adapter or runtime capability. Host invocation remains NOT_RUN; distribution stays `snapshot_only`.


## New private pointer — 2026-12-20

- **HSAR Full-Stack Comparative Intelligence (HFSCI)** — Plugin Creator USER/PRIVATE v0.1.0, one master skill and nine supporting reference files, release `splugrel_6b273563220881919ea1df478d7f8335`.
- Pointer: `plugin-instructions/hsar-full-stack-comparative-intelligence/SOURCE-POINTER.md`.
- Canonical child Git source is not identified. HSO stores package identity, release and one concise skill descriptor only; private skill/reference bodies are not copied into this public parent.
- HMCQMA v1.0.0 is the canonical HSAR methodology; AMDACI is the assurance layer; CPCA is conditional under M3; 4+2 is retained only as a derived compatibility view.
- Catalog registration does not create a host adapter or runtime capability. Distribution remains `snapshot_only`; host indexing/invocation and independent acceptance remain NOT VERIFIED / NOT RUN.


## New private pointer — 2026-12-22

- **Continuous Reconciliation & Evolution Orchestrator (CREO)** — Plugin Creator USER/PRIVATE v0.1.0, six packaged skills; Plugin Creator ID `plugins_6b29e87eb8148191ab25827c7a1075b1`; current release `splugrel_6b29e8818a9c819192d0a8bb271a3275`.
- Pointer: `plugin-instructions/creo/PRIVATE-PACKAGE-REFERENCE.md`.
- Integration record: `docs/CREO-INTEGRATION.md`; PRD: https://app.notion.com/43e99868397f8115867ad9e051c45b54.
- Full private skill/reference bodies remain in Plugin Creator and are not copied into this public parent. No canonical child source or HSO host adapter is established. Distribution remains `snapshot_only`; dispatch remains `BLOCKED_CAPABILITY`.


## New private pointer — 2026-12-22

- **CHSCAO — Context-HyperSensitive Capability Activation Orchestrator** — Plugin Creator USER/PRIVATE v0.1.0; ten packaged skills; Plugin Creator ID `plugins_6b29f885c9bc8191b68d578bf77ec313`; current release `splugrel_6b29f888b02081919dce5a186bb8f7ed`.
- Pointer: `plugin-instructions/chscao/PRIVATE-PACKAGE-REFERENCE.md`.
- Superhead proposal: `docs/hsar/CHSCAO-CAPABILITY-ACTIVATION-SUPERHEAD.md`. CHSCAO is an additive HSAR Capability Activation Superhead, not a seventh forensic spearhead, HSAR case orchestrator or HSO/HACP master control plane.
- Full private skill bodies are not copied into this public HSO parent. Canonical child Git source, redistribution rights, host adapter, indexing, invocation and formal HSAR acceptance remain unverified; distribution stays `snapshot_only`.
