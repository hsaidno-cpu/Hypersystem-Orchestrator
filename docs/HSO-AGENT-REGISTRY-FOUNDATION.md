# HSO Agent Registry Foundation — G1

**Contract:** HSO-AVO-CC-001 v1.0.0  
**Stable ADR:** HSO-ADR-AVO-001  
**Phase:** G1 Agent Registry Foundation  
**Implementation state:** Draft PR; source-derived registry foundation; not merged

## Purpose

G1 gives HSO one source-referenced view of the subjects it may coordinate, inspect, qualify, or govern. It answers four separate questions:

1. **Who is the subject?** Stable identity and canonical source.
2. **What can it do?** Exact capability references, not inferred skill names.
3. **What may it do?** Action-level permission references from the deny-by-default execution policy.
4. **What proves it can do it?** Exact-host qualification and evidence receipts.

The registry is a **derived, read-only projection**. It does not replace or silently copy the authority of existing catalogs.

## Authority and non-duplication map

| Information | Canonical source | Registry behavior |
|---|---|---|
| HSO plugin identity, key, display name, domain and release/version alignment | catalog/plugins.json | Projects one PLUGIN_SPECIALIST subject per catalog identity |
| Source repository, visibility, pin, submodule path and package version | catalog/repositories.json | References source metadata; does not repair missing or inconsistent pins |
| Descriptor and proposed HSAR Superhead registration status | catalog/plugin-descriptor-registry.json | Records whether a descriptor exists and preserves HSAR registration state |
| Executable capability IDs, adapter and exact plugin binding | catalog/hso-runtime-capabilities.json | Projects capability references and adapter identities |
| Allowed actions, authority floor, approval requirement and environment | governance/hso-execution-policy.json | Projects exact action-policy references; no permission is granted here |
| Human approval authority | HSO governance decision registry, including HSO-DC-0004 | Records GOV-01 as a human authority, never as an AI worker |

The generated registry is not a second plugin catalog. A missing descriptor remains missing. Pending descriptor records are kept separately in pending_descriptor_records; a pending descriptor key can overlap an existing plugin-catalog identity. The overlap is explicitly marked and is not treated as a second agent identity. An absent runtime binding remains NOT_CONFIGURED.

## Subject kinds

- PLUGIN_SPECIALIST: plugin identity from the canonical HSO plugin catalog. This is not proof that the plugin can be invoked.
- EXECUTION_ADAPTER: runtime adapter identity derived from the capability registry.
- ORCHESTRATOR_RUNTIME: HSO control-plane runtime component. It is not represented as a specialist model agent.
- HUMAN_AUTHORITY: named governance role such as GOV-01. It is not dispatchable.
- Skills, subskills and tools are not promoted into independent agents merely because they exist in an instruction tree. They require a separate independently invokable identity and exact capability binding.

## Operational and qualification semantics

| Dispatch eligibility | Meaning |
|---|---|
| NOT_CONFIGURED | No exact runtime capability binding exists for this plugin identity |
| REQUIRES_RUNTIME_PROBE | A capability binding exists, but exact-host qualification and a current invocation receipt are not in this registry |
| BLOCKED | Capability is disabled or a required control is not met |
| TEST_ONLY | Capability is explicitly limited to test fixtures |
| NOT_APPLICABLE | Human authority or control-plane component, not an invokable specialist |

Qualification is independent of identity registration. A subject can be present in the registry and still be not configured, blocked, or unqualified. A future QUALIFIED claim requires evidence bound to exact source version/commit, host, adapter version, time and a verifiable receipt digest. A catalog record, passing schema test, or mock receiver is not a live invocation.

Health is initially NOT_PROBED. This static snapshot is not live telemetry.

## Version and identity conflicts

The projection preserves three version observations separately: HSO catalog release version, descriptor Plugin Creator version, and source repository package version. If known values differ, version_reconciliation.status is DRIFT_DETECTED. It does not choose a winner or rewrite a source record.

The descriptor's Plugin Creator identity is compared to the catalog identity. A mismatch is retained as MISMATCH; it does not silently bind the two records.

## Generation and validation

From the repository root:

    python tools/build_hso_agent_registry.py
    python tools/build_hso_agent_registry.py --check
    python tools/validate_hso_agent_registry.py
    python -m unittest tests.test_hso_agent_registry -v

The generated file is catalog/hso-agent-registry.json. The validator checks the JSON Schema, source coverage, adapter/capability mapping, deny-by-default policy references, pending descriptor overlap semantics, and deterministic equivalence with canonical source inputs.

## G1 acceptance boundary

This foundation does not:

- invoke a plugin or skill;
- mark a plugin, worker, model or host as ready from catalog presence;
- create new runtime capabilities or grant permissions;
- change the routing policy or execution policy;
- provision credentials or modify host configuration;
- change GitHub rulesets, merge, deploy or increase autonomy;
- establish production health monitoring or a shared worker service.

Those are separate implementation and acceptance gates. G1 exit requires source coverage, stable subject identity, exact capability/permission references, explicit unknown states, schema/negative tests, and review of all observed identity/version/source conflicts.

**GOV-01 authorization:** G0 has been accepted for the exact approved digest. G1 Agent Registry Foundation is the only authorized implementation scope for this work item. No merge, deployment, credential change or autonomy expansion is implied.
