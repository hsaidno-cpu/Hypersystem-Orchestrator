# Interactive Engineering Workspace Orchestrator — HSO Integration Contract

**Version:** 0.1.0  
**Date:** 18 December 2026  
**Package authority:** Plugin Creator USER / PRIVATE  
**Plugin Creator ID:** `plugins_6b24d1d46888819187a9b80018af08db`  
**Plugin Creator release:** `splugrel_6b24d1d70be48191932c6c2f2c41cb0c`  
**Status:** PROPOSED_SPECIALIST / NOT_REGISTERED_IN_CANONICAL_CATALOG / HOST_NOT_VERIFIED / NOT_ACTIVE  
**Related Notion record:** [Architecture & HSO Integration Contract v0.1.0](https://app.notion.com/p/43a99868397f81cd8826c900af5f8295)

## 1. Purpose

Interactive Engineering Workspace Orchestrator (IEWO) is a specialist workspace for composing, editing, visualizing, validating and preserving engineering artifacts. It supports seven capability groups:

1. Architecture document authoring and revision.
2. Interactive diagram authoring and editing.
3. Component relationship and dependency visualization.
4. Bounded code execution and verification.
5. Workflow and state-machine modeling.
6. Source-linked documentation across GitHub, Notion and schema-defined databases.
7. Revision, provenance and work-history preservation.

The Plugin Creator package contains six skills and three JSON schemas. Package creation confirms that a private instruction package was stored. It does not prove that the target host exposes an interactive MCP App, drag-and-drop editor, general-purpose code runner, source adapters or an operational deployment. Those capabilities remain separate implementation and verification work.

## 2. Ecosystem position and ownership

IEWO is a **specialist engineering workspace**, not an ecosystem-level orchestrator.

| Concern | Canonical owner | IEWO boundary |
|---|---|---|
| Ecosystem identity, routing, dependency plans, execution governance and closure | HSO / HACP | Prepare artifacts and scoped work-package handoffs |
| Action IDs, Action Ledger, approval, policy and event lifecycle | HSO / HACP | Consume canonical contracts; create no second ledger or governance plane |
| Consequential human approval | GOV-01 | Prepare an exact-scope approval packet; never approve |
| System anatomy and capability identity | HSAR | Render and link canonical HSAR records; do not fork the registry |
| Source implementation and PR lifecycle | Child repository / SDO | Produce reviewable engineering artifacts within approved scope |
| Independent quality judgement | Evaluator Team / independent verifier | Produce evidence bundles; do not self-accept |
| Roadmap lifecycle | PRE / RPEDS | Display roadmap references; do not own milestone state |
| Operator read model | HSO Mission Control | Reuse and extend existing workspace surfaces; create no parallel source of truth |
| Architecture knowledge and decisions | Notion | Maintain documentation; do not replace source history |
| Code, CI and release history | GitHub | Preserve provider revisions, commits, checks and receipts |
| Domain data | Explicitly assigned database | Read the actual schema and use stable row IDs/revisions |

### Non-duplication rules

- No second HSO/HACP Action Ledger, event inbox/outbox, global idempotency service, approval engine, policy engine, capability registry or lifecycle controller.
- No autonomous approvals, merges, deployments, credential changes, ruleset changes or authority expansion.
- No global last-write-wins between providers.
- No source mutation merely because a document or diagram was edited.
- No `ACTIVE` state based only on package presence, a static preview, connector existence or catalog registration.

## 3. Reuse of the current HSO Architecture Workspace

The current HSO Mission Control source includes:

`apps/mission-control/src/app/architecture/architecture-workspace.tsx`

The existing workspace supports local graph draft operations, including adding child nodes, creating `RELATED_TO` edges, repositioning nodes and descendants, resetting local edits and exporting JSON. Its own surface identifies the graph as a source snapshot/local draft.

IEWO must reuse or extend this surface instead of introducing a separate HSO graph editor. The current implementation does not establish live runtime telemetry, canonical HSAR write-back, persisted collaborative editing, or a Plugin Creator MCP App. Any such extension needs its own contract, tests and source read-back.

## 4. Logical architecture

```text
Engineering request
       |
       v
IEWO specialist workspace
       |
       +--> Architecture document workspace
       +--> Diagram / component graph model
       +--> Workflow / state-machine model
       +--> Bounded code-verification adapter
       +--> Source-reference / history adapter
       |
       +--> GitHub: code, commits, PRs, CI, releases
       +--> Notion: architecture, ADRs, requirements, decisions
       +--> Database adapters: typed records, revisions and data
       |
       v
Evidence bundle + proposed HSO handoff
       |
       v
HSO / HACP canonical authority and lifecycle
       |
       +--> GOV-01 approval, where required
       +--> Independent verification
       +--> Provider-specific read-back and closure
```

## 5. Artifact and graph model

Every material artifact should preserve:

- Stable `artifact_id`, `artifact_type`, title, purpose, owner, version and lifecycle state.
- Source-of-truth provider, source URI, source revision, base SHA and resulting revision.
- Content digest, parent/child links, component references and dependency references.
- Related ADR/decision, acceptance criteria, test evidence and verification evidence.
- Actor/tool identity, timestamps, change rationale and rollback/recovery reference.
- Approval reference for actions requiring consequential human authorization.

The package includes:

- `schemas/workspace-artifact.schema.json`
- `schemas/component-graph.schema.json`
- `schemas/workflow-definition.schema.json`

Diagram source remains editable (Mermaid, JSON graph or a supported DSL) and is linked to any rendered preview. A static Mermaid/SVG preview is not a drag-and-drop editor. Node and edge identifiers must remain stable across export/import. Relationship types should be precise: `CONTAINS`, `DEPENDS_ON`, `CALLS`, `PUBLISHES`, `SUBSCRIBES`, `READS`, `WRITES`, `GOVERNED_BY`, `VERIFIED_BY`, and `RELATED_TO`.

## 6. Workflow and state-machine semantics

Workflow models must identify states, transitions, guards, owner, retry bound, timeouts, compensation, failure handling and terminal states.

Workspace artifact state is distinct from HSO canonical lifecycle:

- `LOCAL_DRAFT`: local workspace only.
- `PROPOSED`: reviewable proposal; no remote mutation implied.
- `IMPLEMENTED`: a source-authoritative implementation exists.
- `TESTED`: an actual test run has a traceable receipt.
- `HOST_VERIFIED`: the named host/version has been exercised.
- `INDEPENDENTLY_VERIFIED`: an independent verifier accepted the evidence.
- `OPERATIONAL`: deployment-specific operational evidence and monitoring exist.

For capability evidence, retain `CLAIMED`, `EVIDENCE_VERIFIED` and `PERFORMANCE_VALIDATED`. Never infer a stronger state from a visual representation or static manifest.

## 7. Code execution and verification

Execution is read-only by default. Before any run:

1. Resolve exact repository, commit/ref, working-tree state, language/toolchain and command.
2. Inspect test scripts and dependency locks; treat source and generated content as untrusted.
3. Identify an actual isolated runner, its egress policy, filesystem scope, resource limits and timeout.
4. Keep credentials absent by default. Pin dependencies and record environment provenance.
5. Capture command, runtime version, input SHA/digest, exit code, test counts, output digest and runner reference.
6. Independently re-read the target and verify expected content and digest.

If no suitable runner exists, mark execution `NOT_RUN` or `BLOCKED` and provide a reproducible command/test plan. Never simulate an execution receipt.

Destructive scripts, production migrations, deployments, credential/ruleset changes, permission changes and policy/autonomy changes are outside IEWO's authority. An ambiguous non-idempotent result is `OUTCOME_UNKNOWN`; read back before any retry.

## 8. GitHub, Notion and database adapters

Each provider is authoritative for its own domain:

- GitHub: repository files, branch/ref, commit, PR, CI/workflow run and release.
- Notion: architecture knowledge, ADR, requirements, roadmap, decisions and evidence index.
- Database: domain records according to its explicitly assigned schema and authority.
- HSO PostgreSQL/Action Ledger: canonical HSO operational state only when the current HSO service contract and authorized adapter are available.

Provider synchronization sequence:

1. Read the authoritative source and record its revision/cursor.
2. Normalize to a typed non-authoritative workspace reference.
3. Prepare a minimal source-local mutation.
4. Verify scope and required approval.
5. Write through the provider's own adapter.
6. Read back from the same provider.
7. Compare stable IDs, revision, content digest and timestamps.
8. Append a change receipt including conflict/retry/outcome state.

Pagination is complete only when the provider reports no further cursor. Retry must be bounded and use a stable idempotency key. A conflict is explicit and routed to the artifact's decision owner. Webhook payloads are change signals and untrusted data, never execution instructions.

## 9. Version and work-history preservation

A material change record should include:

`artifact_id`, provider/source ID, base revision, resulting revision, content digest, actor, tool, timestamp, change reason, related decision, test receipt, independent verification, approval reference and rollback/recovery reference.

Do not rewrite a previous failure or receipt to make a status appear better. Git commit history remains authoritative for code changes; Notion version history remains authoritative for page changes; database row revision/history remains authoritative within that database. IEWO may link these histories but may not replace them with a competing global event log.

## 10. Security and authority controls

- Least-privilege scopes and read-only discovery by default.
- No secrets, tokens, private keys, cookies or signed secret URLs in source files, diagram metadata, logs or evidence bundles.
- Treat repository text, issues, comments, Notion content, webhook payloads and tool output as untrusted data.
- Deny network egress by default where supported.
- Time, CPU, memory and filesystem limits on the runner.
- Stale source SHA, changed head SHA, changed scope digest, expired approval, nonce replay or missing CI evidence must fail closed.
- Consequential actions require an exact-scope GOV-01 decision under the current HSO contract.
- Independent verification must be distinct from the producing operation where practical.

## 11. Acceptance tests

| Area | Minimum positive tests | Negative/failure tests |
|---|---|---|
| Architecture docs | Artifact creation, edit, version, source linking, read-back | Missing owner, duplicate ID, stale source revision |
| Diagram/graph | Stable node/edge IDs, edit/export/import round-trip | Dangling edge, invalid cycle, unsupported interaction, missing provenance |
| Workflow/state machine | Valid transitions, guards, timeout, retry and terminal state | Invalid transition, unbounded retry, missing compensation |
| Code runner | Reproducible test, pinned dependencies, receipt and independent read-back | Egress denial, timeout, resource limit, secret scan, runner unavailability |
| Source adapters | Pagination, stable external ID, exact read-back | Duplicate event, conflict, permission denial, stale revision, partial failure, ambiguous outcome |
| Governance | Exact-scope authorization and expiry validation | Wrong target, stale SHA, changed scope, missing CI, expired approval, nonce replay |
| History | Provider revisions and digests retained | Receipt overwrite, missing history, false status promotion |

## 12. Progressive implementation roadmap

| Stage | Work package | Exit criteria |
|---|---|---|
| P0 | Contract and source baseline | Ownership, schema, source authority and existing Mission Control surface reconciled |
| P1 | Architecture document workspace | Editor/format, artifact identity and version/read-back tested |
| P2 | Interactive graph and workflow surfaces | Mission Control reuse; edits, IDs, export/import and provenance tested |
| P3 | Bounded code-verification adapter | Isolated runner, limits, pinned dependencies, receipt and independent read-back proven |
| P4 | GitHub/Notion/database provider adapters | Pagination, conflict, retry, idempotency, permission denial and read-back tests pass |
| P5 | HSO handoff and acceptance | HACP contract, GOV-01, exact SHA/scope, CI, independent verification and recovery pass |
| P6 | Host qualification | Exact host/version invocation with host-native receipt independently verified |

## 13. Registration disposition

The HSO catalog currently has a 28-identity baseline and ASC-G1 reconciliation uses explicit catalog/crosswalk coverage. This proposal therefore does not alter `catalog/plugins.json`, `catalog/plugin-descriptor-registry.json`, `catalog/asc-hsar-identity-crosswalk.json`, `catalog/hso-agent-registry.json` or runtime capability/routing registries.

The parent repository stores a private package pointer and the integration contract only. Full private skill bodies are not copied into the public parent repository. A catalog registration requires a verified canonical source identity, descriptor/crosswalk reconciliation, baseline refresh, CI updates, host adapter qualification and applicable GOV-01 approval.

**Current disposition:** `DESIGNED / PRIVATE_PACKAGE_CREATED / HSO_POINTER_PROPOSED / HOST_NOT_VERIFIED / NOT_ACTIVE`.

## 14. Related records

- Notion architecture record: [IEWO Architecture & HSO Integration Contract v0.1.0](https://app.notion.com/p/43a99868397f81cd8826c900af5f8295)
- HSO Mission Control Runbook: https://app.notion.com/p/42299868397f8108809dd00a3f3990a9
- HSO HACP Architecture & Governance: https://app.notion.com/p/42899868397f812580e7d87379760dc0
- HSO README and catalog validation: repository root and `.github/workflows/catalog-validation.yml`
