# HSO OpenClaw Bridge — Integration Proposal

**Component ID:** `hso-openclaw-bridge`  
**Canonical child repository:** [hsaidno-cpu/hso-openclaw-bridge](https://github.com/hsaidno-cpu/hso-openclaw-bridge) (PRIVATE)  
**Child implementation PR:** [#1](https://github.com/hsaidno-cpu/hso-openclaw-bridge/pull/1) (DRAFT)  
**Pinned source branch:** `feat/openclaw-mcp-stdio-baseline`  
**Pinned source head:** `88a90cd2437b22cea5bc1fe70c1412902d9e6191`  
**Exact-head CI:** [run 46792462161](https://github.com/hsaidno-cpu/hso-openclaw-bridge/actions/runs/46792462161) — PASS  
**Lifecycle:** IMPLEMENTATION_BASELINE  
**Acceptance:** PARTIAL  
**Runtime:** NOT_CONNECTED  
**Registration:** PROPOSED_IN_PARENT_CATALOG_DRAFT_PR

## 1. Executive decision

Integrate OpenClaw as the **external agent runtime and multi-channel interaction layer** for HSO. Do not turn OpenClaw into a second HSO, a source-of-truth registry, a GOV-01 authority, or an unbounded executor.

OpenClaw owns its Gateway, agent runtime, channel connectors, sessions, and host-side tool configuration. HSO owns ecosystem identity, capability eligibility, primary-owner routing, task planning, policy, GOV-01 authorization, dispatch eligibility, verification, audit and closure.

The bridge is a protocol and identity boundary between the systems. It is not a new orchestration authority.

## 2. Responsibility ownership

| Concern | Owner | Boundary |
|---|---|---|
| Channel ingress and outbound replies | OpenClaw | Messages are untrusted task input; channels do not grant HSO authority |
| Agent sessions and channel-to-agent selection | OpenClaw | Dedicated HSO agent/workspace; no arbitrary session selection |
| Capability identity and canonical source | HSO + HSAR | Child source remains canonical; HSAR stores identity and provenance |
| Task intake, primary owner and specialist routing | HSO | One primary owner and bounded specialists; no model-directed tool discovery bypass |
| Authorization and GOV-01 approval | HSO | Only HSO verifies the permit; OpenClaw cannot issue or approve |
| External dispatch | HSO runtime + named host adapter | No generic shell or wildcard tool dispatch |
| Local protocol translation | HSO OpenClaw Bridge | Closed schemas, explicit principal mapping, minimal scopes |
| Result integrity, target read-back and closure | HSO | Model-authored success claims are not evidence |
| Independent quality judgement | Evaluator Team | Evaluates evidence, not merely agent prose |

## 3. Protocol topology

### Implemented baseline

```text
OpenClaw agent
    |
    | MCP over local stdio
    v
HSO OpenClaw Bridge v0.1.0
    |
    +--> hso_bridge_status
    |
    +--> hso_plan_preview
          (synthetic SANDBOX only)
```

This baseline opens no network listener and makes no outbound API calls. It does not access HSO registries, invoke specialists or mutate a target.

### Intended topology after separate gates

```text
Chat channels
    |
OpenClaw Gateway
    |
Dedicated HSO agent / session policy
    |
MCP client
    |
HSO OpenClaw Bridge
    |
Authenticated, versioned HSO API
    |
HSO Control Plane
    +--> HSAR identity / source provenance
    +--> Capability eligibility and route arbitration
    +--> HSO execution policy and GOV-01 verification
    +--> Named specialist host adapter
    +--> Evidence ledger / independent target read-back
    |
Signed result envelope
    |
OpenClaw Gateway
    |
Approved channel response
```

The reverse HSO-to-OpenClaw direction may later use a dedicated authenticated Gateway webhook for controlled notifications or task delivery. Do not enable it until sender, agent and fixed-session bindings have been accepted. Gateway WebSocket and A2A remain deferred; they are not needed for the first bounded handoff.

## 4. Initial MCP surface

| Tool | Purpose | Side effect |
|---|---|---|
| `hso_bridge_status` | Read local component readiness | None |
| `hso_plan_preview` | Produce a deterministic plan-only preview | None |

No `exec`, file write, repository mutation, deployment, credential, operator-admin, arbitrary URL, dynamic import or generic dispatch tool is exposed.

Future read-only/request tools may be considered only after HSO publishes a stable external API:
- `hso.capabilities.discover`
- `hso.plan.preview`
- `hso.request.submit`
- `hso.evidence.read`

A submission tool would create a proposal/intake record only. It would not execute the request.

## 5. GOV-01 authorization contract

Every future consequential action must be authorized by HSO, not by the OpenClaw channel, model, agent or bridge.

The permit must bind at minimum:
- Action ID and operation;
- exact target identity and target path/resource;
- requesting principal, channel/agent/session identity and HSO authority mapping;
- repository, base SHA and exact head SHA where source changes are involved;
- plugin/component ID, version, release, source commit and scope digest;
- selected capability, MCP server/tool and canonical endpoint identity;
- request/task digest and declared environment/risk class;
- required CI/test/evaluator evidence;
- GOV-01 approver, expiry, unique nonce and idempotency key.

The bridge validates transport identity and closed request schemas. HSO verifies authorization, consumes the nonce, applies the policy and owns dispatch. A model saying “approved” is not an approval receipt. A stale SHA or changed scope invalidates the authorization. Ambiguous non-idempotent outcomes become `OUTCOME_UNKNOWN`, never auto-retried.

## 6. OpenClaw hardening profile

- Use a dedicated HSO-facing agent and workspace; do not reuse a personal agent with unrelated skills or tools.
- Pair only approved channel senders. Require mentions in shared groups where appropriate.
- Deny host `exec` for the HSO-facing agent. Do not rely on an operator approval prompt as a substitute for HSO authorization.
- Do not grant the bridge identity `operator.admin`, `operator.pairing` or `operator.approvals`.
- Restrict the bridge to an exact MCP server and an exact tool allowlist.
- If a future inbound hook is added, use its own dedicated secret, fixed agent mapping and fixed session policy; never reuse the Gateway password/token.
- Treat inbound messages, attachments, web content, agent outputs and tool results as untrusted data.
- Avoid forwarding full channel histories to HSO; transmit only the minimum task payload and provenance needed for the case.

## 7. Progressive acceptance gates

| Gate | Acceptance target | Exit evidence | Current state |
|---|---|---|---|
| G0 | Architecture and security boundary | Accepted component contract and threat model | PARTIAL |
| G1 | Local MCP baseline | Exact tool list, schema rejection, unit tests, MCP Inspector | PARTIAL |
| G2 | OpenClaw host acceptance | Named OpenClaw version, dedicated agent, successful probe and two tool receipts | NOT_RUN |
| G3 | Authenticated HSO connection | Exact OAuth identity, TLS, audience/scope, HSO contract and read-only API tests | BLOCKED |
| G4 | Governed request handoff | Principal mapping, intake record, route result and GOV-01 permit negative/replay tests | BLOCKED |
| G5 | Verified synthetic execution | One synthetic action, signed host receipt, independent target read-back, audit closure and rollback/timeout evidence | BLOCKED |

Passing G1 or G2 does not imply G3-G5. No production dispatch is part of this proposal.

## 8. Exact-head evidence and open blockers

The child PR exact head `88a90cd2437b22cea5bc1fe70c1412902d9e6191` passed CI run 46792462161 on both Node 24.22.1 and Node 26.12.1. Seven tests passed, including two real MCP stdio client/server integration cases that launched the child process, completed the protocol handshake, listed the exact two tools, invoked status and synthetic preview, rejected a production target and an undeclared extra field, and shut the child process down cleanly. `npm audit --audit-level=high` reported zero vulnerabilities.

The HSO runtime currently executes through a Python engine in GitHub Actions. Mission Control/Supabase endpoints are synchronization and read-model surfaces, not a general-purpose remote task-dispatch API. No accepted HSO command endpoint is available for the bridge to call. A separately governed HSO API service, principal mapping and approval verification are required before remote task submission can be enabled.

Still NOT_RUN or BLOCKED:
- actual OpenClaw installation and host MCP probe;
- MCP Inspector protocol interaction and exact tool catalogue read-back;
- HSO API endpoint, schema and service identity;
- authenticated principal mapping from channel/agent/session to HSO identity;
- GOV-01 permit verifier and durable nonce consumption;
- signed host invocation receipt;
- independent target read-back, audit anchoring and negative security tests.

## 9. Governance disposition

This proposal is intentionally recorded in `catalog/engineering-components.json` with:
- `lifecycle_state=IMPLEMENTATION_BASELINE`;
- `acceptance_state=PARTIAL`;
- `runtime_state=NOT_CONNECTED`;
- `registration_state=PROPOSED_IN_PARENT_CATALOG_DRAFT_PR`.

Do not change it to REGISTERED, VERIFIED, READY or RELEASED until the parent PR is reviewed and merged under GOV-01 process and all state transitions have exact evidence.

No child PR merge, parent PR merge, deployment, credential provisioning, ruleset/permission change or autonomy increase is authorized by this proposal.
