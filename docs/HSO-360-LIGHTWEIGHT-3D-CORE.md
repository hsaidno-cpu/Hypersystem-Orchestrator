# HSO 360° Architecture Observatory: Lightweight Progressive Semantic 3D Core

**Route:** \`/architecture\`  
**Source graph:** \`apps/mission-control/src/lib/architecture/source-graph.json\`  
**Graph contract:** \`contracts/architecture-graph.schema.json\`

## Objective

Represent the HSO ecosystem as a semantic digital-brick workspace. The 3D scene is a navigation and composition surface, not a photorealistic CAD engine. One graph contract powers the spatial scene, object stack, inspector and portable JSON draft.

## Source-backed graph

The renderer consumes a deterministic, read-only projection generated from:

- \`catalog/plugins.json\` — plugin identities, domains, responsibility boundaries and source pointers.
- \`catalog/repositories.json\` — repository identities, roles, pins and submodule paths.
- \`catalog/compatibility-matrix.json\` — declared cross-plugin handoffs.
- \`catalog/distribution-registry.json\` — package status, version metadata and dependency-assessment state.

The generated snapshot at the current engineering-component registry baseline includes 28 plugin identities, 12 external repository records, 6 governance/catalog objects, 7 Mission Control/Observatory components, 2 engineering components and 15 integration connector blocks: 76 nodes and 102 edges including the HSO root and five navigational containers. The HSO parent repository itself is the root platform node.

This is a **source snapshot**, not a live database or runtime graph. All node runtime statuses remain \`UNKNOWN\`. A repository pin is evidence of a recorded source reference, not proof that the remote source is current, package bytes match, a host has installed the plugin, or a call can execute. Registry integration edges represent declared mappings and handoffs only.

Each snapshot pins registry evidence to an immutable parent commit that actually contains the referenced catalog rows. For the current OpenClaw Bridge registration baseline, the pin is `a44e2522bb7e1714dae21d511f0f912b62637744`. A source pin is a reproducible content reference, not proof of runtime invocation.

Run the generator and check for deterministic drift:

~~~bash
python tools/build_architecture_snapshot.py
python tools/build_architecture_snapshot.py --check
python tools/validate_architecture_graph.py
python -m unittest discover -s tests -p 'test_architecture*.py' -v
~~~

When the catalog changes, regenerate the snapshot with the exact commit that contains the catalog state and review the resulting JSON diff. Never relabel a source snapshot as live telemetry.

## Progressive semantic LOD

| Level | Representation | Behavior |
|---|---|---|
| L0 | HSO platform root | Ecosystem identity and overall navigation |
| L1 | Major architecture containers | Plugin portfolio, source repositories, catalog/governance, Mission Control/Observatory |
| L2 | Plugin, repository, registry and service blocks | Primary working view |
| L3 | Integration/contract connector blocks | Detailed handoff topology |

The selected level is a detail ceiling. Nodes deeper than the ceiling and edges with hidden endpoints are removed before rendering. The initial L2 view gives an inspectable ecosystem without forcing every connector detail into the first frame.

## Lightweight rendering budget

- Instanced LEGO body and stud meshes; no individual geometry/material per block.
- \`frameloop="demand"\`: no intentional continuous idle animation loop.
- Device pixel ratio capped at 1.5, antialias disabled and low-power WebGL preference.
- One batched line geometry for visible relationships.
- No real-time shadows, physics, GLTF assets, post-processing or 3D text labels in this slice.
- Metadata and long labels remain in DOM panels.
- Renderer is dynamically imported only on \`/architecture\`; Mission Control landing remains independent.
- Semantic type colors distinguish UNKNOWN blocks; status colors are reserved for evidence-backed states.
- Scene remains spatially navigable through the object stack and inspector when WebGL is unavailable.

The current registry projection is a small baseline. Large-graph performance is not claimed until representative benchmarks are run.

## Digital-brick interaction model

- Select blocks through the scene or object stack.
- Add Plugin, Service, Data or Contract child blocks to a selected L0–L2 container.
- New blocks are \`LOCAL_DRAFT\` and \`UNKNOWN\`; they are not silently registered.
- Connect mode creates \`RELATED_TO\`, not an approved dependency.
- Snap movement relocates the selected block and its descendant hierarchy together.
- Only local draft leaf blocks can be deleted. Source-backed blocks are locked.
- JSON export creates a portable local draft; it does not update GitHub, Supabase or Notion.
- Reset restores the generated source snapshot.

## Provenance and evidence invariants

- A \`DEMO_FIXTURE\` or \`SOURCE_SNAPSHOT\` cannot be authoritative.
- Every source-snapshot node remains \`UNKNOWN\` for runtime status.
- A \`VERIFIED_SOURCE\` reference must have a non-empty source locator.
- A \`VERIFIED\` edge must have an evidence reference to its registry record.
- Parent identities must exist and be at a shallower semantic level.
- Duplicate node/edge IDs, dangling edges, self-links and non-finite positions are rejected.
- Dependency metadata marked \`not_assessed\` remains unknown; an empty current array is not rendered as proof that no dependency exists.
- Optional handoffs and routing relationships are not promoted into hard dependencies.

## Browser acceptance and benchmark harness

The browser suite lives under `apps/mission-control/tests/browser` and imports the actual workspace and scene components. The test harness is built separately with Vite so it can exercise the client workspace without bypassing the authenticated production route.

Automated browser coverage:

- WebGL enabled: source graph counts, L0–L3 projection, node selection, inspector metadata, descendant-aware snap movement, local draft creation, local `RELATED_TO` link and JSON export.
- WebGL disabled: verify that the 2D object stack and inspector remain usable through the Canvas fallback.
- Responsive: narrow 390×844 viewport, no horizontal page overflow, object-stack navigation and L3 visibility.
- Server route: unauthenticated request to `/architecture` must redirect to `/login`; the test uses a local mock Supabase Auth endpoint that returns 401 and does not use production credentials.
- Representative source-anchored render workload: preserve the 72-node / 96-edge HSO source snapshot, then add 428 deterministic synthetic extension nodes and 754 synthetic edges for exactly 500 nodes / 850 edges (L0=1, L1=4, L2=360, L3=135). The full graph remains `DEMO_FIXTURE` / non-authoritative, and node runtime status remains `UNKNOWN`. The benchmark records the runner baseline and a separately labelled low-end approximation.

Benchmark fields include R3F `useFrame` inter-callback intervals during scripted pointer/orbit movement (including scheduling gaps, therefore not a sustained FPS measure), synchronous `WebGLRenderer.render` submission duration, renderer draw calls, renderer geometry/texture counters, first sampled interaction-frame time, JavaScript resource transfer bytes with browser cache disabled, and click-to-inspector latency over a 500-row object stack.

**Interpretation limits:** CPU-throttled Chromium plus SwiftShader is a repeatable CI profile, not a physical low-end phone. The render-submit measurement does not include asynchronous GPU completion. Renderer counters are not total browser/GPU memory. The recorded frame intervals are inter-callback gaps during scripted camera movement, including browser event scheduling gaps; they must not be converted into FPS or treated as a sustained-session performance guarantee. Resource transfer bytes are captured with browser cache disabled so the second profile does not report cached resources as near-zero network transfer. The authenticated active-member and inactive-member cases still require a real authorized test identity/session; the automated mock covers only the unauthenticated rejection path.

Run locally after the Next production build:

~~~bash
npm run browser:build
npx playwright install --with-deps chromium
npm run test:browser
~~~

The benchmark JSON, screenshots/traces on failure, and Playwright report are uploaded as the `hso-360-browser-acceptance-<commit-sha>` GitHub Actions artifact.

## Security and governance

The route requires Supabase Auth and an active \`public.hso_members\` membership, checked server-side. The visualization has no backend write path, credential access, GitHub mutation, source-registry writer, approval endpoint or execution action.

A future persistence/remediation workflow must separate proposals from canonical records and bind every consequential action to GOV-01 approval over exact repository/target, operation, base/head SHA, scope digest, CI evidence, expiry and nonce. A graph selection is never authorization to change the selected system.

## Acceptance state

| Gate | State |
|---|---|
| Source-backed catalog projection | Implemented in generator and static snapshot |
| Graph contract, deterministic snapshot and negative tests | GitHub Actions PASS on the implementation head; browser suite added, execution pending |
| Auth and active-member route gate | Unauthenticated redirect test added; active/inactive member acceptance still requires a real test identity |
| L0–L3 progressive projection | Implemented in client model |
| Instancing and demand rendering | Implemented by design; automated 500-node CI benchmark pending; physical low-end device measurement pending |
| LEGO local composition and JSON export | Implemented in browser state |
| Live Supabase/GitHub/Notion read adapter | Not implemented |
| Live runtime health and invocation states | Not implemented |
| Gap findings and contextual repair proposals | Not implemented |
| Persisted draft/proposal API and governed execution | Not implemented |

### Performance targets, not measured results

Proposed initial targets: 30+ FPS on a representative 500-node graph on a typical laptop and 55–60 FPS on desktop during camera interaction. Measure frame time, CPU/GPU use, memory, route chunk size, first interactive time and selection latency. Do not treat these targets as achieved until tested on named devices.

## Next stages

1. Add read-only adapters and provenance envelopes for live source refresh.
2. Add a dense 2D dependency view for larger graphs.
3. Add findings/gap overlays and analysis-only repair proposals.
4. Add immutable snapshots for architecture time-travel.
5. Add persisted drafts and proposal review, still separate from canonical write paths.
6. Add GOV-01-bound execution only after exact-head and evidence checks.

**No process without record. No progress without evidence. No change without history. No closure without audit.**
