# HSO 360° Architecture Observatory: Lightweight 3D Rendering Core

**Implementation slice:** authenticated local preview  
**Route:** \`/architecture\`  
**Graph contract:** \`contracts/architecture-graph.schema.json\`

## Objective

Represent HSO as an editable semantic LEGO system. The renderer is a spatial navigation layer, not a photorealistic CAD package. One graph contract should eventually power 3D, 2D dependency maps, tables, inspectors and architecture time-travel.

## Current boundary

This branch adds a graph contract and demo fixture, server-side Supabase Auth plus active-member gate, lazy-loaded 3D renderer, progressive level projection, object inspector, block palette, local connections, snap-grid movement, guarded local deletion and JSON export.

The current graph is a non-authoritative fixture with 16 nodes and 15 relationships. It is not connected to Supabase, GitHub catalog, Notion or live plugin runtime. All statuses remain UNKNOWN. The HSMART node is a related-platform reference only; no HSMART-to-HSO integration contract is asserted. Browser edits are local and are never sent to a backend.

## Progressive semantic LOD

| Level | Representation | Default behavior |
|---|---|---|
| L0 | Platform / ecosystem | Show main platform identities |
| L1 | Domain / subsystem | Reveal a subsystem on deeper inspection |
| L2 | Repository / service / data / contract | Reveal component-level structure |
| L3 | Skill / script / endpoint / internal object | Finest detail; load only on demand |

The selected LOD is a detail ceiling. Nodes deeper than the ceiling and edges whose endpoints are hidden are excluded from the renderer.

## Rendering budget

- Instanced LEGO body and stud meshes; no per-node geometry or material allocation.
- \`frameloop="demand"\`: no intentional continuous idle animation loop.
- Device pixel ratio capped at 1.5; antialias disabled; low-power WebGL preference.
- No real-time shadows, physics engine, GLTF assets, post-processing or 3D text labels in the initial slice.
- Metadata and labels stay in DOM panels, not in 3D geometry.
- Renderer is dynamically imported only on \`/architecture\`; the existing Mission Control landing page does not load the 3D scene.
- Instanced mesh frustum culling remains enabled and bounds are recomputed after transforms update.

The current example is small. Large-graph throughput is not claimed until a representative benchmark is run on target devices.

## LEGO interaction rules

- Palette adds Plugin, Service, Data or Contract blocks under the selected parent.
- New blocks are \`LOCAL_DRAFT\` and \`UNKNOWN\`.
- Connect mode creates \`RELATED_TO\`, not a production dependency or approved contract.
- Move controls use discrete grid increments.
- Only a local draft leaf can be deleted. Reference/catalog blocks are locked.
- JSON export produces a review file; it does not update source of truth.

## Evidence invariants

- A \`DEMO_FIXTURE\` cannot be authoritative.
- Every fixture node must remain \`UNKNOWN\`.
- \`VERIFIED\` nodes and edges require a non-empty evidence reference.
- Edge endpoints must resolve; self-links and duplicate identities are rejected.
- Every parent must exist and have a shallower level than its child.
- Repository URLs, names and reference paths do not prove availability, health, authorization or execution.

## Security and governance

The route checks authenticated Supabase user and active \`public.hso_members\` membership server-side. The visualization has no database write path, GitHub mutation, credentials, deployment action or approval endpoint. A future write-capable workspace must separate draft proposals from canonical data and bind every consequential action to GOV-01 approval over exact repository, SHA, scope digest, CI evidence, expiry and nonce.

## Validation

\`\`\`bash
python tools/validate_architecture_graph.py
python -m unittest discover -s tests -p 'test_architecture_graph.py' -v
\`\`\`

Mission Control CI also runs TypeScript checking and Next.js build. Manual browser checks are still required for WebGL available/unavailable, responsive layout, scene selection and route authorization.

## Acceptance state

| Gate | Current state |
|---|---|
| Graph contract and negative tests | Implemented; CI execution pending |
| Auth and active membership gate | Implemented in route; runtime verification pending |
| L0–L3 projection | Implemented; browser verification pending |
| Instancing and demand rendering | Implemented by design; device benchmark pending |
| Local LEGO manipulation and JSON export | Implemented in local browser state |
| Live source adapter / graph snapshot | Not implemented |
| Gap findings and contextual repair proposals | Not implemented |
| Persistence / governed mutation / execution receipt | Not implemented |

### Proposed performance targets, not measured results

Target 30+ FPS on a representative 500-node graph on a typical laptop and 55–60 FPS on desktop during camera interaction. Measure frame time, CPU/GPU use, memory, route chunk size, first interactive time and selection latency. Do not use average FPS alone as proof of quality.

## Next stages

1. Read-only source adapters for catalog, repositories and evidence.
2. Provenance envelope: source authority, exact commit, digest, capture timestamp and freshness.
3. 2D graph view for dense dependency exploration.
4. Gap/finding overlays with analysis-only remediation proposals.
5. Immutable graph snapshots for architecture time-travel.
6. Local draft persistence and a server-side proposal API.
7. GOV-01-bound execution only after exact-head and evidence validation.

**No process without record. No progress without evidence. No change without history. No closure without audit.**
