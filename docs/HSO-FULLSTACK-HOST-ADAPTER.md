# Fullstack & AI Orchestrator — HSO authenticated MCP host adapter

**Status:** IMPLEMENTATION_CANDIDATE / HOST_NOT_CONFIGURED / NOT_INDEXED / NO_LIVE_INVOCATION / CAPABILITY_NOT_REGISTERED

## Identity and immutable source pin

| Field | Exact value |
|---|---|
| Plugin Creator ID | `plugins_6b0d6890c7648191a6e5c6dd3ea03c3c` |
| Plugin key | `multifunctional-fullstack-developer-orchestrator` |
| Version | `0.1.0` |
| Current release | `pluginrel_6b0d6893f67081919ef28ba9773b62b9` |
| Canonical source repository | `hsaidno-cpu/multifunctional-fullstack-developer-orchestrator` (PRIVATE) |
| Source commit | `28aae5b621bb7aa70965e5aff5f9efb1817ebeb0` |
| Source scope digest | `5bbdebfe136cdada85fb709250ba651cc07d59f28adff02d6f24fbbf06cc4cce` |
| Skills | 19 pinned skill IDs and SHA-256 digests in `catalog/fullstack-plugin-source-pin.json` |

HSO stores only identity, provenance and file digests. It does not copy the private SKILL.md bodies into the public parent repository. The private host must independently obtain/index the source and attest the exact same release/commit/scope/digests.

## Host, MCP and OAuth contract

| Field | Exact contract |
|---|---|
| HSO action ID | `plugin.skill.invoke.fullstack-it-ai-engineering` |
| MCP server label | `fullstack_engineering_internal` |
| MCP tool | `invoke_fullstack_engineering_skill` (the only advertised tool) |
| Transport | MCP Streamable HTTP |
| Protocol | `2025-03-26` |
| OAuth grant | `client_credentials` |
| Granted scope | exactly `fullstack:invoke` |
| Audience | exactly the configured MCP endpoint URL, including `/mcp` |
| Machine client | exact configured `HSO_FULLSTACK_OIDC_CLIENT_ID` |
| Token subject | exact configured `HSO_FULLSTACK_OIDC_EXPECTED_SUBJECT` |
| Issuer | exact configured `HSO_FULLSTACK_OIDC_ISSUER` |
| Environment | synthetic, read-only, non-production only |

OAuth tokens are short-lived and never written into receipts or logs. HSO rejects extra scopes, wrong issuer/audience/subject/client, expired or too-short tokens, redirects, non-HTTPS endpoints, and DNS resolution to private/reserved addresses. The resource server must validate the JWT signature and claims against its trusted issuer/JWKS; HSO additionally checks the signed host receipt against the same identity tuple.

## Required environment configuration

These are configuration names, not provisioned secrets. Do not commit values:

- `HSO_FULLSTACK_MCP_SERVER_URL`: HTTPS MCP endpoint ending exactly in `/mcp`.
- `HSO_FULLSTACK_OIDC_TOKEN_URL`: OAuth client-credentials token endpoint.
- `HSO_FULLSTACK_OIDC_CLIENT_ID`: dedicated machine-to-machine principal.
- `HSO_FULLSTACK_OIDC_CLIENT_SECRET`: secret manager reference/value only.
- `HSO_FULLSTACK_OIDC_AUDIENCE`: exact equality with MCP URL.
- `HSO_FULLSTACK_OIDC_ISSUER`: expected issuer URL.
- `HSO_FULLSTACK_OIDC_EXPECTED_SUBJECT`: expected machine-principal `sub`.
- `HSO_FULLSTACK_HOST_RECEIPT_HMAC_KEY`: separate high-entropy host receipt verification key; never reuse OAuth client secret or HSO approval key.

A live host cannot be probed while any required variable is absent. A production credential or deployment is not part of this change.

## MCP tool contract

One exact tool is permitted: `invoke_fullstack_engineering_skill`. Its `operation` enum has only:

1. `INDEX_STATUS`: zero-inference index receipt; returns plugin ID/key/version/release, canonical source repo/commit/scope digest and the exact 19-entry skill ID/SHA-256 registry.
2. `INVOKE`: invokes one pinned skill against a bounded synthetic non-production task and returns the output, its digest and a signed host-native execution receipt.

The client fails closed if the host lists another tool, more than one tool, a different protocol version, or an input schema without the required identity fields. The source index must match all 19 skill hashes exactly, with no missing or duplicate IDs.

## Request and approval binding

The invocation is restricted to `SYNTHETIC_NON_PRODUCTION_READ_ONLY`. The HSO handler enriches the validated task payload with the HSO runtime idempotency key, exact target reference, approval action ID and SHA-256 of the GOV-01 approval nonce. The remote tool schema is closed (`additionalProperties=false`) and distinguishes the exact `INDEX_STATUS` and `INVOKE` request shapes.

The HSO runtime must authenticate a GOV-01 HMAC approval before dispatch. That approval must be bound to action ID, target path, authority, plugin ID/release/version, source commit/scope digest, MCP server/tool, URL digest, skill ID/hash, task ID/request digest, expiry, approver and unique nonce. The adapter validates all bindings again and consumes the approval nonce in the durable local nonce ledger.

Only one `tools/call` is sent. No shell, repository write, filesystem write on the remote host, deployment, permission change, credential management or arbitrary tool execution is authorized. Any timeout or ambiguous response after dispatch becomes `OUTCOME_UNKNOWN`; do not auto-retry.

## Host receipt contract

Host response must include an HMAC-signed `host_receipt` that binds:
- host ID, MCP server label, operation, JSON-RPC request ID and unique MCP call ID;
- exact plugin ID/release/version, source commit and source scope digest;
- skill ID and digest, task ID and request digest;
- result digest and exact target path;
- OAuth issuer, audience, subject, client ID and exact scope;
- issue/expiry time and unique nonce.

The signature is HMAC-SHA-256 over canonical JSON excluding the signature field. HSO validates the signature, claims, identity, request/result digests and expiry, then consumes the receipt nonce. The host and HSO use a separate receipt key provisioned by a secret manager. A model-authored success string or unsigned gateway field is not evidence.

After validating the receipt, HSO writes one bounded local evidence artifact using create-only semantics, reopens the exact path and compares SHA-256. The parent runtime should then independently re-read the same target again before declaring verification complete.

## Current boundary

The adapter source and mock tests are isolated from live runtime capability registration. `catalog/hso-runtime-capabilities.json` remains unchanged. `plugin.skill.invoke.fullstack-it-ai-engineering` therefore remains unavailable and HSO must return `BLOCKED_CAPABILITY` until:
1. a private MCP host is actually deployed and independently source-indexed;
2. issuer, token URL, client identity, secret, expected subject, audience and receipt verification key are provisioned in non-production secret storage;
3. zero-inference host indexing verifies all 19 skill digests;
4. a GOV-01-scoped non-production invocation produces a valid host-native receipt and HSO exact-target readback;
5. Evaluator Team accepts the full evidence bundle.
