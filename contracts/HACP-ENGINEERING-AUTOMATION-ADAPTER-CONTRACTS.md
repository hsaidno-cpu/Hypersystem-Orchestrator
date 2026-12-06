# HACP Engineering Automation Adapter Contracts

**Contract family:** HACP-ENG-AUTO  
**Version:** 1.0.0  
**Status:** PROPOSED / NOT IMPLEMENTED  
**Parent decision:** HACP-ENGINEERING-AUTOMATION-STACK-ADOPTION-001  
**Canonical schemas:** `contracts/schemas/hacp-engineering-automation-envelope.schema.json` and `contracts/schemas/hacp-engineering-automation-receipt.schema.json`

## 1. Non-negotiable rules

1. HSO/HACP owns the Action, Plan, PolicyDecision, Approval, canonical state, evidence acceptance and closure.
2. An adapter may translate and invoke only named, versioned operations within the immutable envelope. It cannot widen the scope, choose a new target or substitute its own authorization.
3. Every request carries an HSO Action ID, Plan ID and digest, capability ID/version, stable idempotency key, operation, target, scope, policy reference, deadline and evidence requirements.
4. Every adapter returns an execution handle promptly and a receipt when work reaches a reportable state. Receipt authenticity and data are verified by HSO; no engine self-report may set VERIFIED.
5. Side-effecting operations are idempotent at the target boundary. The same idempotency key with a different argument digest is rejected as a conflict.
6. Before retry or replay, reconcile the stable correlation against the target engine. Ambiguity becomes OUTCOME_UNKNOWN and is quarantined. Never blind-resubmit.
7. One retry owner per operation. Temporal owns retries for the parent Action activity. Child engine retries must be disabled or explicitly bounded so retry multiplication cannot occur.
8. The worker receives short-lived, audience-bound, Action-scoped credentials, never the GOV-01 session or a general HSO service credential.
9. GOV-01 approval is a separately persisted HACP record. LangGraph interrupts, agent plans, chat messages and workflow pauses are not approval.
10. Adapter contract change, capability version change, source SHA change or operation scope widening requires a new acceptance test and, where scope is material, a new approval.

## 2. Canonical envelope

The normative envelope is defined by the JSON Schema. Its logical form:

```json
{
  "contract_version": "1.0.0",
  "action_id": "HACP-ACT-...",
  "plan_id": "HACP-PLAN-...",
  "plan_revision": 1,
  "plan_digest": "sha256:...",
  "correlation_id": "HACP-CORR-...",
  "idempotency_key": "sha256:...",
  "capability": {
    "capability_id": "hsar.capability.openhands.software-engineering-agent",
    "capability_version": "1.0.0",
    "source_commit": "40-hex-commit"
  },
  "operation": "apply_bounded_patch",
  "target": {
    "system": "git-fixture",
    "repository": "fixture-id",
    "base_commit": "40-hex-commit",
    "environment": "non-production"
  },
  "scope": {
    "allowed_paths": ["src/example.py", "tests/test_example.py"],
    "denied_paths": [".github/workflows/**", "secrets/**"],
    "allowed_tools": ["read_file", "apply_patch"],
    "network_policy_id": "egress-deny-v1"
  },
  "policy": {
    "decision_id": "HACP-POLICY-...",
    "policy_version": "sha256:...",
    "risk_class": "A1",
    "authority_level": "S2",
    "evidence_gate": "G1"
  },
  "approval": {
    "approval_id": null,
    "nonce_ref": null
  },
  "budget": {
    "deadline": "2026-12-06T23:00:00Z",
    "max_attempts": 2,
    "max_duration_seconds": 900,
    "max_cost_units": 100
  },
  "evidence_requirements": [
    "patch_digest",
    "changed_paths",
    "test_report",
    "sbom",
    "independent_target_readback"
  ]
}
```

The example is illustrative only. Production fields, enum values, identifier formats and constraints are defined in the JSON Schema and HACP canonical contracts. The approval object may not be omitted when policy requires approval. A no-approval sandbox action still requires a PolicyDecision record.

## 3. Standard adapter interface

Each adapter implements these logical operations:

| Operation | Required behavior |
|---|---|
| `probe(capability_id, version)` | Verify source identity, version, API compatibility, health and declared operations |
| `submit(envelope)` | Validate all immutable fields, deduplicate by Action/idempotency/correlation, submit once, return stable handle |
| `inspect(handle)` | Read current engine state and native IDs; no side effect |
| `cancel(handle)` | Request cancellation only if the handle maps to the exact Action |
| `reconcile(correlation_id)` | Query the existing engine/target before any resubmission |
| `collect_evidence(handle)` | Return immutable evidence references and digests |
| `normalize_receipt(handle)` | Produce the standard receipt schema and preserve native evidence |

Errors are normalized as:
- `INVALID_CONTRACT`: schema or immutable digest mismatch; non-retryable.
- `NOT_AUTHORIZED`: no valid PolicyDecision/approval or target mismatch; non-retryable.
- `CAPABILITY_UNAVAILABLE`: probe failed or capability revoked; retry only after a new probe.
- `TRANSIENT_ENGINE_ERROR`: retry under the single declared retry owner and only after reconciliation.
- `OUTCOME_UNKNOWN`: submission/execution may have occurred but cannot be proven; quarantine.
- `TERMINAL_EXECUTION_FAILURE`: confirmed terminal failure; recovery policy decides next action.
- `EVIDENCE_INVALID`: receipt signature/digest/reference invalid; never accept as VERIFIED.

## 4. Engine-specific contracts

### 4.1 Temporal adapter — primary Action lifecycle

- Start one workflow with deterministic ID `hacp-action/{action_id}/{plan_revision}`; use an explicit conflict policy that never silently creates a second active workflow for the same Action revision.
- Workflow code is deterministic. Database, network, LLM, agent, Git, Dagger and Kestra calls occur in Activities.
- Persist the Temporal Workflow ID and first confirmed Run ID/correlation in HSO before any retry decision. If start response is lost, query by stable Workflow ID before starting again.
- Signal approval only after HSO verifies and durably commits the signed, exact-scope GOV-01 approval and nonce consumption.
- Queries return workflow progress; they do not return canonical HSO Action state in place of PostgreSQL read-back.
- Cancellation is a command request that must be authorized and audited by HSO.
- Use workflow versioning/patching for compatible deployment of changed workflow code. A source update may not silently change behavior for an in-flight execution.

### 4.2 LangGraph adapter — cognitive graph

Input: graph ID/version, Action/Plan digest, context references, capability allow-list, graph state schema and budget.

Output: structured proposal, node/edge execution summary, checkpoint ID, state digest, evidence references and unresolved questions.

Requirements:
- Persistent PostgreSQL checkpointer; key checkpoints by Action ID and Plan revision.
- Use immutable context references, not unrestricted ambient workspace access.
- Tool calls that can mutate external systems are not exposed to the graph in the first pilot.
- A graph interrupt is PAUSED/NEEDS_OPERATOR only. It does not create an Approval record.
- Output must validate against the requested proposal schema and policy.
- Checkpoint contents are classified, encrypted at rest by the selected store, access-controlled and retained under data-retention rules.

### 4.3 OpenHands adapter — engineering agent

Input: exact repository commit/tree digest, disposable workspace ID, task prompt, allowed paths, allowed tools, environment, budget and no-secret declaration.

Output: diff/patch, changed paths, workspace identity, agent event references, stdout/stderr references, input/output digests and terminal result.

Requirements:
- Use the canonical Software Agent SDK/Agent Server API; Agent Canvas is optional UI only.
- Workspace must be ephemeral, rootless or comparably isolated, and destroyed or quarantined after the run.
- No direct host filesystem, Docker socket, cloud metadata, production API token or unrestricted network route.
- The first pilot permits patch generation in the disposable fixture only. No protected branch push, PR merge, deployment, release or credential change.
- The adapter verifies all changed paths are within the envelope before returning the patch.
- Agent self-review is advisory; Dagger and HSO independent verification remain separate.

### 4.4 Dagger adapter — reproducible pipeline

Input: immutable source tree digest, Dagger module/pipeline digest, pinned engine/SDK/tool image digests, declared tests/scanners and approved secret references.

Output: per-step status, logs/artifact references, test/scanner reports, SBOM, provenance, final output digest and signed/attested evidence where supported.

Requirements:
- Build and test from immutable source content, not a moving branch name.
- Pin module dependencies, base images and tool versions by digest.
- Keep credentials out of source, logs, container layers, output artifacts and cache.
- Do not assume secret exclusion from cache eliminates the need for authorization and data classification.
- Deployment tasks are not included in the first adapter profile.
- Any pipeline cache must be isolated by trust domain and input digest; untrusted agents must not poison trusted release caches.

### 4.5 Kestra adapter — federated operational workflow

Input: exact flow namespace/name/revision, Action ID, correlation key, approved parameters, network profile and data class.

Output: Kestra execution ID, flow revision, state, logs/evidence references, worker identity and timing.

Requirements:
- Kestra is called only from a Temporal Activity for a declared operational/data/integration child job.
- Persist the external correlation and returned execution ID before polling/retry.
- Do not route the parent HACP Action lifecycle to Kestra.
- Disable or tightly bound nested retry behavior so the parent Action does not multiply attempts.
- Kestra OSS remote worker gRPC is blocked until transport encryption and worker identity are independently tested. The initial pilot may use a colocated single-process topology or a verified encrypted private overlay.
- The OSS worker model must not be described as having Enterprise worker groups, mTLS or JWT identity unless separately licensed and verified.

## 5. Standard receipt and evidence chain

Every child execution receipt must bind:
- HSO Action ID, Plan ID/revision/digest and correlation ID;
- capability ID/version and source commit;
- adapter version and contract version;
- engine-native workflow/run/execution ID;
- target identity, exact operation and scope digest;
- stable idempotency key and attempt number;
- workload/worker identity and token audience;
- input/output/artifact digests;
- start/end time and terminal engine status;
- evidence references, retention class and signature/attestation reference where supported.

The HSO verifier independently obtains the target object and checks expected bytes/digests, test reports, scan results, repository state and policy predicates. Engine status, agent output, test green status or receipt signature alone cannot produce VERIFIED.

## 6. Compatibility and versioning

- Contract versions follow semantic compatibility; incompatible major changes require a new adapter version and migration plan.
- Capability versions are independent from upstream repository SHAs.
- Every deployed adapter is pinned to exact source SHA, build digest, API version and dependency lock.
- A changed adapter, workflow type, LangGraph graph version, OpenHands toolset, Dagger module or Kestra flow revision invalidates the prior acceptance for that exact scope until revalidated.
- Maintain positive, negative, malformed, stale-scope, replay, timeout, lost-response and duplicate-delivery tests for each adapter.
