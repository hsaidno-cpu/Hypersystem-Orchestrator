# Agent Team Master Orchestrator — Registration Checklist

**Status:** PROPOSED_REGISTRATION. No catalog identity or live dispatch is enabled by this proposal.

## Identity and provenance
- [x] Private Plugin Creator package created (USER / PRIVATE).
- [x] Plugin ID, release ID, version and package SHA-256 recorded.
- [x] Plugin Creator file listing read back; 13 package files returned, no missing or size-limited paths.
- [ ] Decide whether a canonical child source repository is required; this proposal does not assume one.
- [ ] Reconcile source rights, version parity and private-source visibility for any future source mirror.
- [ ] Map the private package identity to one governed HSO component identity.

## HSO / HACP integration
- [ ] Reconcile current `catalog/plugins.json`, capability registry, route rules, HSAR identity and HACP contracts.
- [ ] Add positive/negative routing triggers and explicit boundaries against Plugin Agent Orchestrator, WSO, SDO, Evaluator Team and HSO/HACP.
- [ ] Confirm one primary owner per Work Package and reuse canonical HSO Action identity/state.
- [ ] Do not create a duplicate Action Ledger, registry, approval system, audit lifecycle or task state machine.
- [ ] Define a named adapter with exact endpoint, protocol, auth audience/scopes, secrets, network rules and allow-list.
- [ ] Define invocation and health receipts, idempotency, timeout/retry, recovery, revocation and independent read-back.

## Verification and host evidence
- [ ] Validate package contract and schema compatibility against current HSO source.
- [ ] Run functional, negative, integration and regression tests against exact commit SHA.
- [ ] Test prohibited operations, stale approval, scope drift, expired approval, digest mismatch and duplicate execution.
- [ ] Run one named-host synthetic sandbox invocation only after scoped approval and adapter readiness.
- [ ] Preserve host invocation receipt, artifact digest, CI run and independent HSO target read-back.
- [ ] Obtain independent review and record residual risk.

## Governance and release
- [ ] Submit exact Action ID, target, operation, file scope, base/head SHA, scope digest, evidence, expiry and nonce for GOV-01 disposition.
- [ ] Keep catalog registration blocked until the source/identity/route/verification gates pass.
- [ ] Obtain separate launch approval before production deployment or autonomy expansion.
