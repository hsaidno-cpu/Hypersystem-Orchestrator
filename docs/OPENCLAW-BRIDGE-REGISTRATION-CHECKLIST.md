# OpenClaw Bridge — Registration Checklist

**Status:** PROPOSED_IN_PARENT_CATALOG_DRAFT_PR  
**Canonical child:** `hsaidno-cpu/hso-openclaw-bridge` (PRIVATE)  
**Child PR:** #1 DRAFT  
**Source head:** `88a90cd2437b22cea5bc1fe70c1412902d9e6191`  
**Exact-head CI:** run 46792462161 PASS

## Source and identity
- [x] Dedicated private child repository created under `hsaidno-cpu`.
- [x] Child source identity, branch and exact head pinned in the proposal registry.
- [x] Initial source architecture, MCP baseline, security policy, setup guide and acceptance matrix added.
- [x] Exact-head CI passed on Node 24.22.1 and 26.12.1, including two real MCP stdio client/server integration tests and npm audit with zero vulnerabilities.
- [ ] Child implementation PR reviewed and merged by separate GOV-01 decision.
- [ ] Release tag and immutable release attestation created after source acceptance.

## HSO / HSAR integration
- [x] Engineering Component proposal added to the parent registry with explicit draft state.
- [x] HSO vs OpenClaw ownership and no-duplication boundary documented.
- [ ] HSAR canonical anatomy and capability identity read-back accepted.
- [ ] HSO external API contract and policy endpoint published.
- [ ] Principal identity mapping contract accepted.

## OpenClaw host acceptance
- [ ] Pin exact OpenClaw release and supported runtime version.
- [ ] Create dedicated HSO agent/workspace.
- [ ] Deny host `exec` and broad Gateway operator scopes for the HSO agent.
- [ ] Configure only the two initial MCP tools.
- [ ] Run `openclaw mcp status --verbose`, `openclaw mcp probe hso-bridge` and `openclaw mcp doctor hso-bridge --probe`.
- [ ] Run MCP Inspector; retain raw initialize, tools/list and tools/call evidence with secrets redacted.
- [ ] Verify host-side tool policy and channel sender allowlist.

## Authorization and runtime
- [ ] Connect only to an accepted HSO endpoint over TLS with component-specific OIDC identity.
- [ ] Verify exact issuer, audience, subject, client identity and scope.
- [ ] Implement GOV-01 permit verifier, exact Action ID/target/digest binding, expiry and nonce replay prevention in HSO.
- [ ] Prove request submission cannot bypass HSO route or policy checks.
- [ ] Implement a signed host-native invocation receipt.
- [ ] Perform independent target read-back and digest comparison.
- [ ] Test stale approval, nonce replay, unauthorized sender, prompt injection, schema abuse, timeouts, ambiguous outcomes and safe rollback.

## Governance
- [ ] Evaluator Team reviews source and evidence independently.
- [ ] GOV-01 disposition references the exact child PR head and exact parent PR head.
- [ ] Do not merge either PR, deploy, provision credentials, change permissions/rulesets or increase autonomy before the required separate execution authorization.
