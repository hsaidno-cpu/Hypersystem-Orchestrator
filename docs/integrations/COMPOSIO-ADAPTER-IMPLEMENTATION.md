# Composio External Integration Adapter — Assessment and Implementation Contract

**Document ID:** HSO-COMP-ADAPTER-001  
**Version:** 0.1.0  
**Status:** IMPLEMENTATION DESIGN / NOT HOST-ACCEPTED  
**Assessment date:** 2026-12-30  
**Target:** HSO/HACP, HSMART, BIM-SALABIM/SYSDEV  
**Implementation branch:** `feat/composio-provider-adapter-20261230`  
**Base commit:** `faa31a5551e28225a89820e99d3dfcfda55b53fe`

## 1. Decision and architectural placement

Composio is evaluated as an **External Integration & Execution Infrastructure** provider. It is not a master orchestrator, governance plane, canonical ledger, capability-verification authority, or approval authority.

The authoritative chain remains:

`GOV-01 → HSO/HACP → HSO Action Ledger / Policy / Capability Registry → bounded provider adapter → Composio → external provider`

HSO/HACP remains authoritative for Action identity, plans, policy decisions, approval state, canonical lifecycle state, retry ownership, reconciliation, evidence acceptance and closure. External applications remain authoritative for their own records: GitHub for source and CI; Notion for human-readable knowledge and decisions; Slack for messages; Google Drive for documents; Linear/Jira for their own work items.

Composio may translate and execute named provider operations. It may not widen an HSO envelope, infer approval, update canonical HSO state, or declare a capability VERIFIED.

## 2. Existing assets reused (no parallel framework)

The inspected HSO main baseline already contains:
- `contracts/HACP-ENGINEERING-AUTOMATION-ADAPTER-CONTRACTS.md`
- `contracts/schemas/hacp-engineering-automation-envelope.schema.json`
- `contracts/schemas/hacp-engineering-automation-receipt.schema.json`
- `docs/PLATFORM-ADAPTER-MATRIX.md`
- `integrations/founder-skill/adapter.py` as a provider-neutral, fail-closed adapter implementation pattern.

The HACP adapter contract is currently marked **PROPOSED / NOT IMPLEMENTED**. This Composio work therefore extends that existing contract family; it does not create a second envelope, receipt schema, Action Ledger, retry controller, or adapter registry.

The existing envelope schema has `additionalProperties: false`. Do not inject Composio-specific fields into it. Provider tool mapping, account binding, toolkit version, connection reference, and operational limits belong in a versioned adapter/capability configuration held and governed by HSO. Secrets and access tokens must never appear in the envelope, repository, receipt, Notion, Slack, or logs.

## 3. WP-01 — Capability & Integration Assessment

### 3.1 Application inventory and order

| Priority | Application | HSO/HSMART need | BIM-SALABIM/SYSDEV need | Initial operations | Connection state at assessment |
|---|---|---|---|---|---|
| P1 | GitHub | Repository, commit, PR and exact-SHA CI evidence | Federated repository context, engineering changes and CI evidence | Read repository, branch, tree, content at immutable ref, PR metadata, check runs | ACTIVE |
| P2 | Notion | Architecture decisions, WP documentation, evidence index and knowledge reconciliation | Architecture, domain and SYSDEV knowledge references | Search/read; controlled create/append after auth | Connection initiated; user authorization pending |
| P3 | Slack | Engineering alerts and operational coordination | Engineering notifications | Search/read; controlled send after channel and content validation | Connection initiated; user authorization pending |
| P4 | Google Drive/Docs | Source documents and external technical artefacts | Reference documents and design artefacts | Search/read first; writes only if later justified | Not connected |
| P5 | Linear/Jira | Optional issue/project tracking only if existing operational usage is established | Optional work-item interface | Read-only discovery first | Not connected; candidate, not adopted |

Do not connect every candidate by default. WP-01 has not established a need to add both Linear and Jira. Select one only if repository/Notion discovery demonstrates a real source-of-work gap. Do not create a competing project database.

### 3.2 Permission profile

- GitHub P1: read-only for the first vertical slice. No merge, push, branch protection/ruleset change, release, deployment, secret, webhook, or permission operations.
- Notion P2: read/search plus narrowly scoped page creation/append. No workspace-wide destructive operations, page replacement, or archive.
- Slack P3: search/read and send only to an explicitly identified channel after payload review. No admin, user management, channel creation, or broad broadcast.
- Google Drive P4: metadata/search/download read-only initially. No sharing, permission changes, deletion, or file replacement.
- Linear/Jira P5: read-only inventory until a system-of-work decision exists.

Use provider least privilege and named connection aliases. The connection alias is a lookup into the secret/auth boundary, not a credential. No token is copied into HSO Action payloads.

### 3.3 Cost and feasibility

Exact Composio plan limits, per-tool pricing, connected-account charges, execution quotas, and overage terms were not exposed by the connected session. Record cost as **UNVERIFIED**, not zero. Before production activation, capture the selected plan, included usage, marginal execution cost, rate limits, retention terms, and provider pass-through costs.

Operational feasibility is strongest for GitHub because the connection is ACTIVE and the read-only operations were exercised. Notion and Slack are blocked on user authorization. Google Drive and issue trackers remain unconnected and are not in the first vertical slice.

### 3.4 Risk register

| Risk | Required control |
|---|---|
| Tool schema drift or renamed tool slug | Pin discovered tool slug/schema version in adapter config; schema contract tests; fail closed on drift |
| Excessive OAuth scopes | Least-privilege connection, named account alias, provider-side scope review |
| Wrong repository/ref/PR selected | Owner/repository allowlist and exact SHA binding |
| Duplicate writes or replay | HSO Action Ledger idempotency, correlation reconciliation, target read-back; no blind retry |
| Partial cross-app synchronization | Transactional HSO inbox/outbox, per-provider receipt, reconciliation and OUTCOME_UNKNOWN quarantine |
| Provider outage/rate limit | One HSO retry owner, bounded backoff, deadline and cost ceiling |
| Tool response treated as truth | Independent HSO target read-back and verification |
| Secret leakage | Short-lived scoped auth where supported; never serialize credentials into envelope/evidence/logs |
| Provider lock-in | Provider-neutral HSO adapter contract; Composio is one implementation |
| Cross-app data overreach | Explicit data classification, minimal fields, retention and destination policy |

## 4. WP-02 — HSO Composio Adapter Contract

### 4.1 Adapter identity

- Adapter ID: `hso.external-provider.composio`
- Provider: `composio`
- Contract family: existing `HACP-ENG-AUTO`
- Initial profile: `github.read-only.v1`
- Adapter lifecycle: `PROPOSED → IMPLEMENTED → TESTED → VERIFIED → HOST_VERIFIED`
- Current state: `IMPLEMENTATION DESIGN`; host/runtime acceptance is not claimed.

### 4.2 Boundary and request mapping

The adapter accepts only an HSO-authorized, schema-valid HACP envelope. It resolves the capability ID/version to an allowlisted Composio toolkit/tool slug and a named connection reference using HSO-controlled configuration.

The adapter must validate:
1. Contract version and immutable envelope fields.
2. Action/plan/correlation IDs and plan/scope digests.
3. Capability ID/version and pinned adapter configuration.
4. Exact target owner, repository, resource and immutable ref.
5. Operation is in the registered allowlist.
6. PolicyDecision, approval reference and nonce requirements are satisfied by HSO before dispatch.
7. Deadline, attempt and cost budgets.
8. No raw credential, arbitrary URL, arbitrary tool slug, or caller-supplied account override is accepted.

The Composio tool slug is selected by the adapter registry, not by an untrusted caller or model-generated string. Tool arguments are built from validated envelope fields; arbitrary pass-through arguments are forbidden.

### 4.3 Initial read-only GitHub allowlist

The following discovered Composio tools were exercised or selected for the first profile:
- `GITHUB_GET_A_REPOSITORY`
- `GITHUB_GET_A_COMMIT`
- `GITHUB_GET_A_TREE`
- `GITHUB_GET_REPOSITORY_CONTENT`
- `GITHUB_LIST_BRANCHES`
- `GITHUB_LIST_PULL_REQUESTS`
- `GITHUB_GET_A_PULL_REQUEST`
- `GITHUB_LIST_CHECK_RUNS_FOR_A_REF`

The profile must reject every mutation tool, including file writes, branch updates, PR merge, release, deployment, permission and ruleset operations. Discovery does not grant execution authority.

### 4.4 Authentication boundary

- User authorization is completed through Composio's connection flow.
- HSO stores only a connection/account reference and required metadata, not raw access tokens.
- Runtime credentials are retrieved through the approved secret/auth boundary and scoped to the provider operation.
- Connection status must be checked before invocation; missing, expired, revoked or ambiguous connections fail closed.
- A user's Composio connection does not become GOV-01 approval.
- Provider authorization and HSO PolicyDecision are independent gates.

### 4.5 Execution, idempotency and error semantics

HSO remains the sole retry owner. Read-only calls may be retried within the Action budget when safe. For any future write operation, the adapter must reconcile by stable correlation and target state before retrying. Same idempotency key with a different argument digest is a conflict. Lost/ambiguous outcomes become `OUTCOME_UNKNOWN`; never blindly resubmit.

Normalize failures using the existing HACP contract vocabulary:
- `INVALID_CONTRACT`
- `NOT_AUTHORIZED`
- `CAPABILITY_UNAVAILABLE`
- `TRANSIENT_ENGINE_ERROR`
- `OUTCOME_UNKNOWN`
- `TERMINAL_EXECUTION_FAILURE`
- `EVIDENCE_INVALID`

### 4.6 Receipt and evidence

Reuse the existing HACP receipt schema. Preserve:
- HSO Action/Plan/revision/digests and correlation ID;
- capability and adapter ID/version;
- engine ID = Composio and provider-native execution reference;
- target provider, repository/resource, exact ref and operation;
- input/output digest, start/end time, status and attempt;
- provider evidence URLs and SHA-256 digests.

A Composio success response is an execution observation, not verification. HSO must independently re-read the target and validate expected identity, SHA, status, bytes/digests and policy predicates. Only the HSO Verification Engine can set VERIFIED; GOV-01 review and approval remain separately recorded.

### 4.7 Cross-application synchronization contract

Notion and Slack integrations are separate child operations under HSO Actions. They are not a distributed transaction. Use HSO transactional outbox/inbox and per-provider receipts:
1. Persist intended action and correlation in HSO.
2. Execute one provider operation.
3. Persist provider execution reference and receipt.
4. Read back the target object/message.
5. Verify expected content and identity.
6. Mark each child operation independently.
7. Reconcile partial completion; quarantine ambiguous outcomes.
8. Never report cross-app completion until every required child action is verified.

No global bidirectional overwrite. GitHub remains authoritative for code/CI; Notion for its own knowledge pages; Slack for its own messages.

## 5. WP-03 — GitHub Read-Only Vertical Slice

The ChatGPT-hosted Composio GitHub connection was ACTIVE. Read-only probes successfully retrieved:
- metadata for HSO, HSMART and BIM-SALABIM;
- exact main commit references and recursive repository trees;
- seven existing architecture/contract documents at exact commit refs;
- check runs for all three exact main SHAs;
- open PR inventories for all three repositories;
- HSO PR #128 metadata and 14 check runs bound to its exact head SHA.

Evidence is recorded in `evidence/composio/wp03-github-readonly-vertical-slice.json`.

Important boundary: this proves the hosted Composio GitHub tool path and data retrieval. It does **not** yet prove an HSO-deployed Composio adapter, HACP runtime dispatch, Action Ledger integration, credential isolation, or production host invocation. Those remain NOT_RUN.

## 6. WP-04 to WP-07 — staged disposition

| Work package | Disposition | Exit evidence |
|---|---|---|
| WP-04 Controlled Cross-App Synchronization | BLOCKED on Notion/Slack authorization | Read/write scopes, page/channel targets, idempotent outbox, read-back and partial-failure recovery tests |
| WP-05 SYSDEV and BIM-SALABIM Integration | PLANNED | SYSDEV context and WP compiler consume provider-neutral contracts; no BIM runtime dependency on Composio |
| WP-06 Verification, Security & Acceptance | NOT_STARTED | Negative, replay, permission, schema drift, timeout, retry, rate-limit, cost/resource and independent review evidence |
| WP-07 Capability Registry Registration | BLOCKED | Exact source/build pins, adapter conformance, security review, host invocation receipt and GOV-01 acceptance |

## 7. Acceptance gates

No capability is registered as verified until all applicable gates pass:
- G0: assessment, source lineage and provider terms recorded;
- G1: adapter contract/schema and tool allowlist validated;
- G2: auth, least privilege, policy and secret boundary tested;
- G3: read-only exact-SHA vertical slice reproducible;
- G4: negative/replay/schema-drift/timeout/partial-failure tests pass;
- G5: HSO independent target read-back and receipt verification pass;
- G6: host/runtime invocation evidence exists;
- G7: GOV-01 review and approval are separately recorded.

## 8. Explicit non-goals

This work does not:
- replace HSO/HACP, Temporal, Action Ledger or Capability Registry;
- create a second orchestrator or project database;
- authorize autonomous merge, deploy, release, credential or ruleset changes;
- modify HSO/HSMART/BIM-SALABIM main branches;
- register Composio as VERIFIED or HOST_VERIFIED;
- add Composio to BIM-SALABIM's end-user runtime or low-resource BIM core.

## 9. Current implementation status

WP-01 assessment and WP-02 design are documented on an isolated HSO feature branch. WP-03 hosted GitHub read-only probes have been executed and evidence captured. WP-04 is awaiting Notion and Slack authorization. WP-05 is staged behind the HSO adapter contract. WP-06 and WP-07 are not started.

This branch is a reviewable implementation proposal, not a merge or production acceptance.
