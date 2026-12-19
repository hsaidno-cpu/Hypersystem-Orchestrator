# HSMART–HSO Agent Team Master Orchestrator — Registration Proposal

**Proposed identity:** `hsmart-hso-agent-team-orchestrator`  
**Package version:** `0.1.0`  
**Role:** project/workload-level agent-team architect and bounded coordination specialist  
**Status:** **PROPOSED_REGISTRATION**  
**Private Plugin Creator package:** https://chatgpt.com/plugins/plugins_6b1f50acd5548191bc2740ace781d629

## Purpose

Design minimum-viable AI agent teams for real workflows. Produce use-case analysis, agent topology, ownership/RACI, contracts, prompts, handoffs, dependency DAGs, governance, security, verification, seven-day pilot, deployment/change management and operations plans.

## Ownership boundaries

- **HSO/HACP** remains the only ecosystem master orchestration and governance plane, canonical Action lifecycle and Action Ledger.
- **This plugin** owns project-specific team architecture, handoff contracts and pilot blueprint only.
- **Plugin Agent Orchestrator** retains agent-product lifecycle and runtime ownership.
- **WSO** retains workflow/SOP/process architecture.
- **SDO** retains source engineering and release lifecycle.
- **Evaluator Team / independent verifier** retain independent judgement.
- **GOV-01** retains human approval authority.

This is not a second master orchestrator, agent runtime, Action Ledger, capability registry, policy service, approval engine, dispatcher or audit lifecycle.

## Package and provenance

See [the architecture document](../../docs/AGENT-TEAM-MASTER-ORCHESTRATOR.md) and [the manifest pointer](orchestrator.manifest.json).

The Plugin Creator package is USER / PRIVATE. This public repository intentionally stores metadata and a private package pointer only. It does not mirror the private skill body, references or schemas. The ZIP SHA-256, Plugin Creator identity, release, and version are recorded in the manifest.

## Integration status

- Plugin package created and source read-back confirmed.
- HSO catalog identity: NOT_REGISTERED.
- Canonical child source repository: NOT_CREATED.
- HSO MCP/remote adapter: NOT_CONFIGURED.
- Live host invocation: NOT_ATTEMPTED.
- Host verification, deployment and operations: NOT_ASSESSED.

No live HSO integration is claimed. No endpoint, credential, adapter or host binding is invented.

## Registration checklist

- [ ] Reconcile plugin identity and ownership against current HSO/HSAR/HACP catalogs.
- [ ] Confirm source/package rights, version and digest lineage; keep private instruction content private.
- [ ] Confirm whether a canonical child source repository is required and authorized.
- [ ] Add non-overlapping positive/negative routing definitions and compatibility contracts.
- [ ] Reuse existing HSO capability and Action contracts; do not create a duplicate registry or ledger.
- [ ] Define and register one named adapter with endpoint, auth audience/scopes, allow-list, idempotency and receipt contract.
- [ ] Verify health probe, invocation receipt and independent HSO target read-back on one named host.
- [ ] Run schema, functional, negative, integration and regression tests on exact source SHA.
- [ ] Obtain independent review and exact-scope GOV-01 disposition.
- [ ] Obtain a separate launch approval before deployment or autonomy changes.

Do not add this identity to `catalog/plugins.json` or enable dispatch until the checklist is evidenced and the required GOV-01 gate is satisfied.
