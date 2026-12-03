# FreeLLMAPI Integration Contract for HSO

**Status:** PROPOSED / DESIGN-ONLY / UPSTREAM-SOURCE-REVIEWED / ENDPOINT-NOT-PROVISIONED / CREDENTIALS-NOT-PROVISIONED / NO-LIVE-INFERENCE / NOT-RUNTIME-ENABLED  
**Decision scope:** register a bounded external inference-provider path for HSO development without changing HSO execution authority, plugin ownership, or autonomy policy.  
**Parent baseline:** `hsaidno-cpu/Hypersystem-Orchestrator@bab0665e817487f68274cb6dc93b15be6bef9440`  
**Upstream reviewed:** `tashfeenahmed/freellmapi@3ded1ad9b36985f7736e9a0713bf0cbe944c29d1`  
**Review date:** 2026-12-03

## 1. Executive decision

FreeLLMAPI is a candidate **external inference gateway** for HSO. It aggregates configured model providers behind an OpenAI-compatible API and has a separate MCP surface. HSO should consume it as a model-provider dependency, not as an orchestrator, plugin registry, governance authority, or trusted executor.

Two integration paths are distinct:

1. **HSO-to-FreeLLMAPI inference (preferred HSO path):** HSO host/runtime sends a bounded, non-streaming request to `POST /v1/chat/completions`. The upstream documents the OpenAI-compatible base URL as `http://localhost:3001/v1` for a local installation and a unified bearer key from its dashboard.
2. **ChatGPT-to-FreeLLMAPI tool bridge (account-side path):** FreeLLMAPI exposes an MCP endpoint at `/mcp`, including `healthcheck`, `list_models` and `ask_freellmapi`; its documented local ChatGPT path uses a private Secure MCP Tunnel. This makes inference callable as a tool in a ChatGPT conversation. It does **not** replace or change the model that powers ChatGPT itself.

The current ChatGPT account is on the Free plan. OpenAI's current custom-MCP availability documentation lists full custom MCP support for Business and Enterprise/Edu; Pro can connect custom MCP servers with read/fetch permissions, while Free is not listed as eligible. Therefore, the account-side custom MCP path is **BLOCKED_BY_ACCOUNT_PLAN** at this baseline. Do not claim that a tunnel, plugin, or account connection is active.

## 2. Responsibility boundaries

| System | Owns | Must not own |
| --- | --- | --- |
| ChatGPT account | Human-facing reasoning, task framing, review and GOV-01 interaction | FreeLLMAPI credentials, HSO production execution, or model-provider routing policy |
| FreeLLMAPI | Provider-key custody, model catalog, model routing/fallback, inference, quota/usage metadata | HSO plugin identity, task authorization, repository writes, deployment approval or plugin execution |
| HSO | Capability selection, source/version pinning, governance, input classification, approval, execution policy, verification, audit and final acceptance | Provider API keys or unreviewed model-generated execution authority |
| GitHub | Canonical HSO source, commits, PRs, CI and release evidence | Secret storage or runtime provider-key custody |
| Secret manager | Scoped runtime credentials | Source-of-truth architecture or audit decisions |

FreeLLMAPI output is untrusted model output. It may inform a draft, analysis or candidate plan, but it cannot approve itself, select an arbitrary tool, authorize a write, bypass GOV-01, or change HSO policy.

## 3. Integration topology

### 3.1 Preferred HSO inference route

```text
HSO task / specialist
        |
        v
HSO input-classification + policy gate
        |
        v
bounded inference-provider interface
        |
        | HTTPS + scoped bearer credential
        v
FreeLLMAPI /v1/chat/completions
        |
        v
configured upstream model providers
        |
        v
normalized inference result + usage / routing metadata
        |
        v
HSO schema validation + independent evaluation
        |
        v
proposal / plan only
        |
        v
existing GOV-01 approval + controlled execution gates
```

The initial provider interface must be limited to text inference. It must not expose arbitrary HTTP, MCP tool execution, shell access, file writes, GitHub mutations, deployment, credential management, or a general-purpose agent loop.

### 3.2 ChatGPT account-side route

```text
ChatGPT conversation
        |
        v
custom MCP app / Secure MCP Tunnel
        |
        v
FreeLLMAPI /mcp
        |
        +--> healthcheck
        +--> list_models
        +--> ask_freellmapi
        |
        v
FreeLLMAPI inference router
        |
        v
configured model provider
```

This route is optional and separate from the HSO provider client. It is blocked for the current Free account by OpenAI custom-MCP availability. Upgrading an account does not itself establish a connection: the user/workspace administrator must still configure the app, select the tunnel, review discovered tools and verify authentication.

### 3.3 Network placement

The upstream describes FreeLLMAPI as local-first and single-user. Its normal local API origin is `http://127.0.0.1:3001`; the default self-hosted setup binds locally. A GitHub-hosted runner cannot reach the user's `localhost`. Therefore:

- Local development may use loopback HTTP from a process on the same machine.
- A remote HSO runtime requires an explicitly provisioned HTTPS endpoint or a separately approved private-network tunnel.
- Do not publish port 3001 directly to the public internet merely to make a runner or ChatGPT reach it.
- Do not place a private tunnel identifier, tunnel runtime key, FreeLLMAPI key, or provider key in Git, PR text, issue comments, screenshots or logs.

## 4. Initial API contract

The upstream documents an OpenAI-compatible API:

- Base URL: `http://localhost:3001/v1` for local development.
- Inference endpoint: `POST /v1/chat/completions`.
- Authentication: `Authorization: Bearer <FreeLLMAPI unified key>`.
- Model: `auto`, a concrete model ID, or an upstream-supported routing profile such as `auto:<profile>`.
- Initial request mode: non-streaming; `stream=false`.
- Initial scope: text-only; no tools, image inputs, audio, video or embeddings.

Proposed HSO environment bindings (names only; no values committed):

| Variable | Purpose | Secret? |
| --- | --- | --- |
| `FREELLMAPI_BASE_URL` | Approved API origin plus `/v1` | No, but must be allow-listed |
| `FREELLMAPI_API_KEY` | Unified gateway bearer token | **Yes** |
| `FREELLMAPI_MODEL` | Explicit model or `auto` profile | No |
| `FREELLMAPI_TIMEOUT_SECONDS` | Bounded request timeout | No |
| `FREELLMAPI_ENABLED` | Explicit feature flag, default false | No |

The adapter must reject missing credentials, malformed base URLs and unapproved remote origins. Remote origins require HTTPS. Plain HTTP is allowed only for a same-host loopback development target. Redirects must not be followed with an Authorization header. Responses must have a strict size limit and be validated before their contents enter a workflow.

The upstream gateway key is not interchangeable with provider keys. Provider keys remain inside FreeLLMAPI's encrypted credential store; HSO receives only the minimum unified token needed to invoke the gateway.

## 5. Security and governance requirements

1. **Default off:** `FREELLMAPI_ENABLED=false`; no runtime capability is registered or enabled by this design document.
2. **Least privilege:** use a dedicated, revocable FreeLLMAPI unified key. Do not reuse a dashboard/session credential or ChatGPT credential.
3. **Endpoint control:** allow-list the intended origin; require TLS remotely; reject redirects and unexpected DNS/address targets. Do not accept a model-generated URL.
4. **Data minimization:** synthetic prompts first. Do not send private plugin instructions, provider keys, access tokens, personal data, raw customer records, private repository contents or security evidence until a separate data-classification review permits it.
5. **No tool execution in P0:** the provider adapter returns text and usage metadata only. Tool calls and structured external actions remain disabled.
6. **No self-approval:** inference output is never an approval receipt. GOV-01 remains the sole human approver for governed changes.
7. **Bounded retry:** do not automatically replay an inference request after an ambiguous post-dispatch timeout. A retry may cause duplicate provider usage. Any later retry policy must be provider-specific, tested and explicitly bounded.
8. **Audit without content leakage:** record timestamp, action/request ID, requested model, returned model, route metadata, usage, latency, outcome and response digest. Do not log bearer tokens or raw prompts/responses by default.
9. **Independent validation:** parse and validate model output as untrusted input. A generated plan must pass HSO's schemas, ownership checks, dependency checks, policy checks and required approval before execution.
10. **No autonomy increase:** this integration does not enable autonomous plugin dispatch, merges, deployments, credential changes, policy changes or cross-repository writes.

## 6. Acceptance plan and evidence gates

| Gate | Required evidence | Current state |
| --- | --- | --- |
| F0 — upstream identity | Canonical upstream repo, license and reviewed immutable source commit | PARTIAL: public upstream and MIT badge identified; reviewed commit recorded above; release/license provenance still needs verification |
| F1 — local service | FreeLLMAPI installed on an authorized machine; dashboard reachable; provider key added by owner | NOT_RUN |
| F2 — API smoke | `GET /v1/models` and one synthetic non-streaming `POST /v1/chat/completions` succeed | NOT_RUN |
| F3 — credential safety | Unified key stored only in a secret manager; log/commit scans show no secret exposure | NOT_RUN |
| F4 — HSO client contract | Isolated adapter, mocked HTTP tests, input/response validation, timeout and redirect tests | NOT_IMPLEMENTED |
| F5 — live sandbox inference | One approved synthetic request from a named HSO host, exact source SHA, route/usage metadata and independently inspectable receipt | NOT_RUN |
| F6 — reliability/security | Quota/rate-limit/fallback behavior, malformed responses, oversized responses, redaction and ambiguous-timeout behavior verified | NOT_RUN |
| F7 — ChatGPT app | Eligible account/workspace, configured Secure MCP Tunnel, successful tool discovery and one user-approved inference call | BLOCKED_BY_ACCOUNT_PLAN |

### Required live evidence for F2/F5

- Exact FreeLLMAPI source commit and installed build/version.
- Endpoint origin and transport classification (local loopback or approved HTTPS).
- Model requested and model served.
- HTTP result, gateway request/execution ID and routing metadata when returned.
- Usage/token metadata and observed quota behavior.
- Synthetic request/response digest; redact response content from shared evidence unless necessary.
- Exact HSO commit, test result and a receipt that ties the invocation to that commit.
- Confirmation that no tool, file, repository, deployment or policy action was performed.

A successful `/v1/models` response proves endpoint reachability only. It does not prove inference, routing quality, provider fallback, model suitability or HSO runtime integration.

## 7. Implementation sequence

**P0 — local proof, no HSO runtime change**
- Install FreeLLMAPI on the user's development machine.
- Add provider keys directly in its dashboard; test from its Playground.
- Verify `/v1/models` and one synthetic `/v1/chat/completions` call locally.
- Keep the service loopback-only.

**P1 — isolated HSO provider adapter**
- Implement a small HTTP client using the official OpenAI-compatible contract.
- Add mock tests for auth header isolation, URL policy, timeout, redirects, HTTP errors, response-size limits, JSON shape and redaction.
- Keep the client outside the HSO runtime capability registry; no automated dispatch.
- Run exact-head CI on a dedicated PR branch.

**P2 — supervised HSO sandbox pilot**
- Provision the service endpoint and unified key through an approved secret manager.
- Use one named host, one synthetic task, one selected model profile and one request.
- Require explicit GOV-01 approval bound to the exact action, source SHA, endpoint digest, model/profile, request digest, expiry and nonce.
- Produce a read-back-verifiable receipt. Do not retry an ambiguous dispatch.

**P3 — optional ChatGPT tool connection**
- Only after the account/workspace is eligible for custom MCP, configure the FreeLLMAPI private Secure MCP Tunnel using environment-provided secrets.
- Verify the server identity and discovered tool list. Initially allow `healthcheck`, `list_models` and a manually invoked `ask_freellmapi` only.
- Review data sent to external model providers on every task class. No HSO write or execution tools are included in this connection.

**P4 — broader adoption**
- Consider model profiles by task class (coding, analysis, vision, long-context) only after measured evaluation, privacy review, cost/quota tracking, failure testing and GOV-01 acceptance.
- Keep FreeLLMAPI replaceable behind a provider-neutral HSO inference interface. Do not bind HSO identity or orchestration semantics to one gateway.

## 8. Explicit non-claims

This proposal does not claim that FreeLLMAPI is installed, that any provider key has been added, that the current ChatGPT account is connected, that a tunnel exists, that HSO can reach a live inference endpoint, that a model has been invoked, or that an HSO runtime capability is enabled. No credentials have been requested, read, created or committed. No production data has been sent to FreeLLMAPI.

## 9. Upstream references

- [FreeLLMAPI canonical repository](https://github.com/tashfeenahmed/freellmapi)
- [Reviewed upstream commit](https://github.com/tashfeenahmed/freellmapi/commit/3ded1ad9b36985f7736e9a0713bf0cbe944c29d1)
- [FreeLLMAPI install and deployment guide](https://github.com/tashfeenahmed/freellmapi/blob/3ded1ad9b36985f7736e9a0713bf0cbe944c29d1/docs/en/install/01-install.md)
- [FreeLLMAPI API reference](https://github.com/tashfeenahmed/freellmapi/blob/3ded1ad9b36985f7736e9a0713bf0cbe944c29d1/docs/en/api/01-rest-api.md)
- [FreeLLMAPI ChatGPT Secure MCP Tunnel guide](https://github.com/tashfeenahmed/freellmapi/blob/3ded1ad9b36985f7736e9a0713bf0cbe944c29d1/docs/en/clients/01-agent-clients.md#chatgpt-private-secure-mcp-tunnel)
- [FreeLLMAPI supported agents, including Codex CLI](https://github.com/tashfeenahmed/freellmapi/blob/3ded1ad9b36985f7736e9a0713bf0cbe944c29d1/docs/en/clients/02-supported-agents.md)
- [OpenAI — connecting custom MCP servers in ChatGPT](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)
- [HSO controlled runtime contract](../HSO-SUPER-ORCHESTRATOR-RUNTIME.md)
- [HSO P0 Remote MCP pilot](../HSO-P0-REMOTE-MCP-SKILL-INVOCATION-PILOT.md)
- [HSO execution policy](../../governance/hso-execution-policy.json)
