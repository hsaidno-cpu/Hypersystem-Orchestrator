# Autonomous Specialist Coordination (ASC)

**Component ID:** \`HSO.ASC-001\`  
**Version:** \`0.1.0\`  
**Implementation status:** \`PLAN_ONLY_IMPLEMENTED_ON_FEATURE_BRANCH\`  
**Dispatch status:** \`NOT_ATTEMPTED\`  
**Host activation:** \`NOT_ESTABLISHED_BY_ASC\`  
**Production status:** \`NOT_PRODUCTION_READY\`

## 1. Purpose

Autonomous Specialist Coordination (ASC) is the HSO coordination service that turns a structured mission into an evidence-labelled plan across the specialist ecosystem.

ASC resolves specialist ownership from the existing HSO routing policy, constructs dependency-aware work packages, identifies sequential and parallel work waves, checks declared capabilities against the HSO capability registry and execution policy, and emits bounded handoff contracts with explicit blockers.

ASC is an internal HSO control-plane service. It is not a new plugin-catalog identity, a child-plugin repository, an execution runtime, an approval authority, or an independent verification authority.

The intended outcome is not a larger agent count. It is a shorter and more reliable path from a mission to a verified capability.

## 2. Placement and authority

The intended control relationship is:

\`HSMART governance and architecture → HSO ecosystem control plane → HACP policy and authorization → ASC coordination → approved execution adapter → Evidence Factory → independent Verification Engine\`

Responsibilities remain separate:

| Component | Authority |
|---|---|
| HSMART | Architecture doctrine, governance principles and cross-ecosystem policy |
| HSO | Ecosystem ownership, route policy, shared contracts, dependency and handoff coordination |
| HACP | Policy enforcement, action authorization, approval verification, action ledger and execution control |
| ASC | Mission decomposition, route resolution, work scheduling, specialist assignment and handoff packaging |
| Specialist | Domain analysis or implementation within its accepted responsibility |
| Execution runtime | Performs only the bounded action selected by HACP |
| Evidence Factory | Collects and packages source, execution and result evidence |
| Verification Engine / Evaluator | Independently checks the result against the acceptance contract |

ASC cannot grant itself authority. It does not issue or approve Action Contracts, change policy, mint GOV-01 approvals, or declare work verified. \`requested_by\` is attribution metadata, not an authenticated principal or approval.

The coordinator uses the HSO routing, capability, catalog and execution-policy registries. It does not create a second plugin directory or copy private plugin instructions into the parent repository.

## 3. Relationship to existing HSO components

ASC deliberately reuses existing mechanisms rather than creating a competing orchestrator:

| Existing HSO component | ASC relationship |
|---|---|
| \`catalog/hso-routing-policy.json\` | Authoritative source for one primary owner and bounded supporting specialists |
| \`catalog/plugins.json\` | Identity and source-state lookup; not proof of invocation |
| \`catalog/hso-runtime-capabilities.json\` | Adapter registration lookup; not proof that a host is live |
| \`governance/hso-execution-policy.json\` | Action scope, authority floor, environment and approval requirements |
| \`tools/plan_hso_workflow.py\` | Validates a caller-declared plan; ASC additionally resolves ownership from registered task types |
| \`tools/hso_super_orchestrator.py\` | Existing controlled execution and verification runtime; ASC v0.1 does not dispatch into it |
| \`contracts/hso-runtime-workflow.schema.json\` | Existing execution envelope remains the HACP/runtime boundary |
| HSAR | Specialist/system anatomy and capability knowledge; ASC consumes routeable identities, not private instruction bodies |

There are three distinct operations:

1. **ASC planning:** determine who should own each work package and what must be true before execution.
2. **HACP authorization:** decide whether a specific Action Contract may execute, including approval, target, scope, base/head SHA, nonce and expiry checks.
3. **Runtime execution:** invoke a configured, trusted handler and record its actual effect.

A plan does not become an execution request merely because the plan is valid.

## 4. v0.1.0 scope

### Included

- Strict JSON mission contract with no caller-supplied primary owner or supporting specialist.
- Task-type route resolution using the current HSO routing policy.
- Exactly one primary owner per work package.
- Bounded supporting specialists copied from the registered route, not inferred by keyword or selected by the caller.
- Deterministic topological ordering and parallel-ready coordination waves.
- Dependency blocker propagation.
- Capability registry checks with explicit evidence boundaries.
- Execution-policy checks for action registration, authority floor, environment, action side-effect class and approval requirement.
- Per-work-package scope digest and mission digest.
- SHA-256 source snapshot for route, capability, policy, catalog, runtime and ASC contracts/implementation.
- Machine-readable handoff contracts, warnings and blockers.
- Independent verification requirement carried into the handoff without claiming that verification occurred.

### Explicitly not included

- Natural-language intent classification or semantic specialist routing.
- Plugin, skill, agent, MCP or API invocation.
- Generic host adapter or general-purpose plugin dispatcher.
- Live host probing from the planner.
- Repository writes, commits, pull requests, merges, deployments or credential changes.
- Automatic approval issuance or acceptance.
- Automatic conflict adjudication or majority voting.
- Automatic retries, compensation or distributed scheduling.
- Mission closure, capability promotion or autonomous changes to HSAR/Capability Registry.
- Notion or external-system write-back.

These omissions are intentional. The repository currently has a plan-only planner and a constrained sandbox runtime, while generic specialist invocation remains unconfigured. ASC must expose that boundary instead of pretending it has disappeared.

## 5. Mission input contract

The input contract is \`contracts/hso-asc-mission.schema.json\`.

Each mission declares:

- \`mission_id\`, objective and requester attribution.
- Action authority and target environment.
- Optional evolution intent: \`REUSE\`, \`COMPOSE\`, \`INTEGRATE\`, \`EXTEND\`, \`BUILD\`, \`VERIFY\` or \`DECOMPOSE_AND_RECOMPOSE\`.
- Mission success criteria.
- One or more work packages.

Each work package declares:

- A unique \`package_id\`.
- A registered \`task_type\`.
- Explicit dependency IDs.
- A requested write scope.
- References to input artifacts, not embedded secrets or unrestricted payloads.
- A target. Repository targets require repository, branch and exact baseline SHA; repository-write scopes additionally require the exact proposed head SHA.
- Expected output and acceptance criteria.
- Whether independent verification is required before closure.

The caller does **not** declare \`primary_owner\`, \`supporting_specialists\`, \`approval_status\`, \`approval_receipt\`, \`dispatch\` or \`invoke\`. Those values are either resolved by policy or are not accepted by ASC.

Supported write scopes are \`READ_ONLY\`, \`SANDBOX_WRITE\`, \`PARENT_REPOSITORY_BRANCH_WRITE\`, \`CHILD_REPOSITORY_CHANGE\`, \`EXTERNAL_SIDE_EFFECT\` and \`PRODUCTION_RELEASE\`. ASC v0.1 only plans read-only work and the existing isolated sandbox actions. Parent-repository branch writes, child-repository changes, external side effects and production release are blocked; parent/child repository writes require exact base and head SHA plus a bounded GOV-01 approval path. Higher scopes require their own HACP contracts and authorization evidence.

## 6. Routing and specialist assurance

ASC calls the existing \`hso.resolve_route(task_type, routes, catalog)\` resolver. The route registry is authoritative for ownership. Unknown task types fail closed; ASC does not guess based on words in the objective.

Every assignment reports:

- Identity and role: primary owner or supporting specialist.
- Identity type: HSO control-plane component or plugin catalog identity.
- Current source state, repository pointer, source classification, declared version, version-alignment and source-sync state where available.
- \`invocation_status = NOT_ATTEMPTED\`.
- An assurance label that distinguishes control-plane responsibility from catalog-only identity.

A plugin's presence in the catalog, an HSAR record, a Plugin Creator package, an instruction snapshot, a skill definition or a declared route is not proof of host indexing, host activation, invocation, or successful specialist performance.

The current routing registry intentionally includes routes that cannot yet run through a verified host adapter. For example, generic \`plugin.skill.invoke\` is not registered as an enabled runtime capability. The narrow SKILL ANALYZER P0 Remote MCP capability remains separate: it still requires its exact host preflight, scoped approval and a real invocation receipt. ASC does not infer that P0 readiness from the registry row.

## 7. Capability and policy semantics

ASC reads the route, capability, execution-policy and plugin registries once and records their SHA-256 values in the output source snapshot.

| Capability registry state | ASC result | Meaning |
|---|---|---|
| No entry | \`NOT_REGISTERED\` | Hard blocker |
| Entry disabled | \`DISABLED\` | Hard blocker |
| Test-only entry | \`TEST_ONLY\` | Hard blocker outside its test fixture |
| Enabled non-test entry | \`REGISTERED_HOST_PROBE_REQUIRED\` | Static registration only; live probe not run |

ASC does not call \`discover_capabilities()\` automatically. This avoids making a planning command perform network preflight or other host interactions. A separate controlled operator action must obtain the live capability receipt.

For each package ASC also checks:

- Whether the route's action exists in the HSO execution policy.
- Whether the mission authority meets both the action and write-scope minimum.
- Whether the requested environment is allowed by the action policy.
- Whether the declared write scope is compatible with the action's side-effect class.
- Whether the action or requested scope requires scoped approval.

An action requiring approval, and every parent-repository branch write, is reported as blocked for ASC v0.1. An ASC mission cannot include an approval assertion to clear that block. At a later dispatch boundary, HACP must verify the exact, unexpired, nonce-bound Action Contract and approval receipt against the target, operation, base/head SHA, scope digest and CI evidence.

## 8. DAG, waves and failure semantics

ASC reuses the HSO deterministic topological-order function. It also calculates coordination waves:

- A package enters a wave only after every declared dependency has completed its preceding planning gate.
- Packages in the same wave have no dependency ordering between one another and may be considered for future parallel execution.
- The current version only describes those parallel-ready groups. It does not start workers or execute them concurrently.
- Unknown dependencies, duplicate IDs, self-dependencies and cycles are rejected.
- A blocked dependency propagates a blocker to downstream packages.
- A dependency that still requires a host probe propagates a warning, not an invented success.

ASC v0.1 does not adjudicate conflicting specialist conclusions. Conflicts must remain explicit and be referred to the designated decision owner or an independent evaluator. Majority vote is not a substitute for evidence, domain ownership or human approval.

## 9. Evidence, scope binding and handoff

The plan output contract is \`contracts/hso-asc-plan.schema.json\`.

Each work package receives a SHA-256 \`scope_digest\` over its mission ID, package ID, task type, write scope, target, input artifact references, expected output and acceptance criteria. The whole mission receives a separate \`mission_digest\`.

The output records the exact hashes of the routing policy, runtime capability registry, execution policy, plugin catalog, HSO runtime implementation, ASC implementation and ASC input/output contracts.

The handoff contract contains source references, target, one primary owner, bounded supporting specialists, expected output, acceptance criteria and the independent-verification requirement.

The status vocabulary is intentionally strict:

- \`PLAN_VALIDATED_WITH_BLOCKERS\`: at least one package is blocked by a missing capability/action, authority, scope, environment, approval or dependency.
- \`PLAN_VALIDATED_HOST_PROBE_REQUIRED\`: the static plan is coherent, but required live capability probes have not been run.
- \`dispatch_status = NOT_ATTEMPTED\`: no specialist or runtime dispatch occurred.
- \`verification_status = REQUIRED_NOT_PERFORMED\`: independent verification is still required; mission closure is not allowed.

No state produced by ASC v0.1 means \`INVOKED\`, \`HOST_VERIFIED\`, \`EVIDENCE_VERIFIED\`, \`PERFORMANCE_VALIDATED\` or \`MISSION_CLOSED\`.

## 10. Run the plan-only coordinator

From the HSO repository root:

\`\`\`bash
python -m pip install -r requirements-test.txt
python tools/asc_coordinator.py examples/asc-mission.example.json
\`\`\`

Write output to a separate file:

\`\`\`bash
python tools/asc_coordinator.py examples/asc-mission.example.json --output /tmp/asc-plan.json
\`\`\`

Run the focused tests:

\`\`\`bash
python -m unittest tests.test_asc_coordinator -v
\`\`\`

Run the complete repository suite:

\`\`\`bash
python -m unittest discover -s tests -v
\`\`\`

The example mission intentionally includes plugin routes whose generic invocation capability is not registered. A valid result should therefore expose blockers. A zero exit code means the mission and output contracts were valid, not that specialists ran or the mission succeeded.

## 11. Integration roadmap and acceptance gates

| Gate | Target | Required evidence |
|---|---|---|
| ASC-G0 | Contract and architecture freeze | Reviewed schemas, ownership boundary, threat model and exact-source snapshot |
| ASC-G1 | Registry-backed discovery | HSAR/catalog reconciliation and source-state read-back; no catalog-only claim promoted |
| ASC-G2 | Evidence-aware routing | Host-native capability receipts, exact versions, source pins, permission scopes and route negative tests |
| ASC-G3 | HACP-controlled dispatch | Exact Action Contract, authorization and expiry checks, adapter allowlist, no self-approval |
| ASC-G4 | Multi-specialist execution | Sequential/parallel execution receipts, idempotency, durable state, lease and failure recovery evidence |
| ASC-G5 | Integration and independent verification | Artifact lineage, conflict register, independent verifier, negative tests and read-back |
| ASC-G6 | Closed-loop capability evolution | Verified result updates capability evidence and feeds 9E assessment without discarding recoverable value |

ASC v0.1 implements the **planning and coordination-contract slice only**. It is not evidence that G0-G6 are complete. Subsequent gates must be opened separately, one verified capability and one bounded adapter at a time.

## 12. ZERO WASTE and 9E alignment

ASC carries the mission's evolution intent but does not make irreversible capability decisions. A blocked or unsuitable specialist is not automatically removed from the ecosystem.

The prescribed response is:

1. Deconstruct the gap into source, identity, host, permission, compatibility, evidence and performance causes.
2. Determine whether the capability can be reused, composed, integrated, extended or rebuilt.
3. Preserve useful artifacts and provenance.
4. Recompose the capability and require fresh verification before promotion.

This connects ASC's operational coordination to HSMART's 9E evaluative/evolutionary flow while preserving a hard distinction between a candidate capability, a registered capability, a host-invoked capability and an independently verified capability.

## 13. North Star and operating metrics

The North Star remains **Time to Verified Capability**, measured from mission acceptance to an independently verified capability outcome.

Candidate measures include:

- Correct primary-owner routing rate.
- Specialist host-readiness coverage.
- Blocker discovery rate before dispatch.
- Dependency and parallel-wave efficiency.
- Specialist invocation success rate, based only on host-native receipts.
- Rework and repeated-work rate.
- Evidence completeness and lineage coverage.
- Independent verification pass rate.
- Cost and elapsed time per verified capability.

ASC v0.1 emits planning evidence only. It does not yet calculate operational performance metrics or claim a measured improvement in Time to Verified Capability.
