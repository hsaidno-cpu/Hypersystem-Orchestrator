# IEWO MCP App Runtime v0.2.0

## Runtime surfaces

- Mission Control UI: `/architecture/iewo`
- Existing architecture editor: reused from `/architecture` through the same `ArchitectureWorkspace` React component and graph model.
- MCP Streamable HTTP endpoint: `/api/iewo/mcp`
- MCP Apps UI resource: `ui://iewo/engineering-workspace.html`
- The view is bundled into `public/iewo/mcp-app.html` by `npm run build:iewo-app`.

The MCP app is registered as an interactive tool plus an HTML resource using `_meta.ui.resourceUri`. It is rendered only by a host that implements the MCP Apps extension. A conventional MCP client may expose its tools without rendering the view.

## Host security configuration

Required server-only environment variables before enabling the MCP endpoint:

- `IEWO_MCP_BEARER_TOKEN`: randomly generated secret of at least 32 characters.
- `IEWO_MCP_ALLOWED_HOSTS`: comma-separated exact host header allowlist.

The route fails closed with HTTP 503 until both are present. Do not place these values in `NEXT_PUBLIC_*`, browser JS, Notion content, the repository or sandbox environment.

The Mission Control browser route continues to require Supabase Auth and an active `hso_members` record. MCP clients use the separate bearer boundary. An MCP bearer token does not imply HSO authority.

## Isolated code execution

The runner uses the Vercel Sandbox SDK in a disposable session with:

- `persistent: false`;
- `networkPolicy: "deny-all"`;
- one vCPU;
- maximum 15-second command timeout;
- 64 KiB code input cap and 12,000-character output cap;
- no provider tokens or application secrets passed into the sandbox.

Required server-side environment variables:

- `VERCEL_TOKEN`
- `VERCEL_TEAM_ID`
- `VERCEL_PROJECT_ID`
- `IEWO_SANDBOX_IMAGE`, a digest-pinned sandbox image reference ending with `@sha256:<64 hex chars>`.

Without every item, the runner returns `RUNNER_NOT_CONFIGURED` and executes nothing. A non-zero exit code is test output, not an acceptance decision. The Vercel account must separately qualify Sandbox creation; source code alone is not host evidence.

## Provider adapter contracts

### GitHub

- Reads all pages through the provider's `Link: rel="next"` chain.
- Requires an expected contents/blob SHA for an update.
- Computes a stable idempotency key from provider, target, operation, base revision, content digest, HSO Action ID and scope digest.
- Re-reads after a mutation and compares the exact saved content digest.
- A 409/422 is reconciled by read-back; an ambiguous transport failure becomes `OUTCOME_UNKNOWN`.
- Read requests retry 429/5xx with a bounded backoff. Writes are never blindly retried.

### Notion

- API request version is pinned to `2026-03-11`.
- Reads all block children using `has_more` and `next_cursor`.
- Adds a deterministic operation marker and verifies the marker plus normalized block content on read-back.
- Checks `last_edited_time` before writing and again immediately before append.
- Notion's API does not provide an atomic compare-and-swap for the page revision. The adapter therefore requires an injected canonical HSO/HACP operation lease; the timestamp check is only a conflict detector and cannot replace that lease.

### Supabase / PostgREST

- Reads using bounded HTTP Range pagination and stops only on a short page or known terminal count.
- Updates existing rows only when their current revision equals the expected revision.
- Uses a stable primary key for create/upsert conflict handling.
- Re-reads by stable ID and verifies the exact digest.
- Requires a user-scoped access token and normal RLS. Service-role credentials are not used by the browser or code sandbox.

## Governance contract

Provider writes require an operation bound to:
- HSO Action ID;
- provider and exact target;
- operation kind;
- expected base revision;
- content digest;
- scope digest;
- GOV-01 approval reference where the operation is consequential.

Each adapter receives an injected `OperationAuthority` interface. The concrete implementation must validate the canonical HSO/HACP Action Ledger and acquire/release its scoped lease. A supplied approval reference alone is not proof of approval. No local substitute ledger is created.

The current MCP tools are limited to status, local artifact validation, non-mutating plan preparation and bounded code execution. No remote source-write tool is exposed until the HSO authority bridge exists and passes exact-host verification.

## Verification state

This commit introduces source implementation and unit tests. It is not a merge or deployment. Provider credentials, sandbox image, MCP bearer, concrete HSO authority bridge, exact-host invocation, live provider pagination/read-back receipts and independent host verification remain separate acceptance gates.

**HSO disposition:** `PROPOSED_SPECIALIST` · excluded from the 28 identities · no dispatch capability · not ACTIVE.
