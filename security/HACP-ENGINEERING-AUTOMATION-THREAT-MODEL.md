# HACP Engineering Automation Stack — Threat Model

**Version:** 1.0.0  
**Status:** PROPOSED / PRE-IMPLEMENTATION  
**Decision:** HACP-ENGINEERING-AUTOMATION-STACK-ADOPTION-001  
**Method:** STRIDE + abuse-case analysis  
**Scope:** Temporal, LangGraph, OpenHands, Dagger, Kestra and their HACP adapters

## 1. Security objectives

1. Preserve HSO as the only authority for Action identity, policy, approval, lifecycle status, verification and closure.
2. Prevent an agent or worker from executing beyond the exact Action, target, operation, path, network, time and resource scope.
3. Prevent duplicate or ambiguous side effects across retries, workflow replay, lost responses and worker restarts.
4. Protect code, prompts, source metadata, checkpoints, credentials, approval receipts and evidence from unauthorized access or tampering.
5. Ensure every accepted outcome can be independently reproduced or read back and is attributable to a pinned source, adapter and workload identity.
6. Fail closed when source identity, authorization, transport, scope, result or evidence cannot be established.

## 2. Assets and trust boundaries

| Asset | Security requirement | Owner |
|---|---|---|
| HACP Action/Plan/Approval/PolicyDecision ledger | Integrity, ordering, durable nonce consumption, access control and backup | HSO PostgreSQL 16 |
| GOV-01 approval signing and nonce records | Non-repudiation, exact-scope binding, one-time use, expiry and revocation | HSO Approval Service |
| Capability registry and source pins | Provenance, immutable version, license/security state and revocation | HSAR |
| Temporal workflow history | Access control, retention, deterministic replay and data minimization | Temporal operator; HSO correlates |
| LangGraph checkpoints | Confidentiality, integrity, expiry and tenant/Action isolation | HSO checkpoint store |
| OpenHands workspaces and tool events | Filesystem, process and network isolation; no ambient secrets | OpenHands adapter/worker |
| Dagger pipeline cache/artifacts | Content integrity, cache isolation, secret non-disclosure, provenance | Dagger adapter |
| Kestra flow definitions and worker channel | Flow integrity, worker identity, transport confidentiality and authorization | Kestra adapter/operator |
| Receipts and evidence | Integrity, provenance, retention and independent verification | HSO Evidence/Verifier |
| GitHub and Notion sources | Exact SHA, permission scope and no unapproved writes | Source-specific adapter |

Trust zones:
- **Z0 — GOV-01 and human operator:** human identity and approval UX.
- **Z1 — HSO/HACP control plane:** policy, approval, Action ledger, dispatcher, verifier and audit.
- **Z2 — Durable orchestration:** Temporal server and HSO-owned Temporal workers.
- **Z3 — Cognitive/agent execution:** LangGraph runtime and OpenHands Agent Server/workspaces.
- **Z4 — Build/operational engines:** Dagger engine and Kestra server/worker.
- **Z5 — External sources and targets:** GitHub, Notion, Supabase, registries and APIs.
- **Z6 — Evidence archive:** immutable or append-only evidence and audit retention.

No trust zone inherits authorization merely because it is network-adjacent to another zone.

## 3. STRIDE analysis

| Threat | Example | Impact | Required mitigations | Required test |
|---|---|---|---|---|
| Spoofing | Rogue worker registers as Temporal/OpenHands/Kestra worker; forged receipt claims another Action | Unauthorized execution or false evidence | OIDC/workload identity, mTLS or authenticated private overlay, short-lived audience-bound tokens, adapter-side identity binding, signed receipt where supported | Rogue worker, wrong audience, expired token and receipt replay rejected |
| Tampering | Agent alters files outside allow-list; graph mutates Action scope; flow revision changes after approval; poisoned Dagger cache | Unauthorized code or corrupted execution | Immutable envelope; signed/digested source and flow revisions; allow-listed paths/tools; cache trust partition; content digests; HSO revalidation before dispatch and verification | Altered scope, source SHA, flow revision and cache poison rejected |
| Repudiation | Agent/worker denies a tool operation; engine claims completion without attributable logs | Unprovable execution | Append-only HSO event chain, engine IDs, worker identity, timestamps, trace IDs, input/output digests and receipt references | Reconstruct full Action from audit and exact engine run |
| Information disclosure | Prompt injection exfiltrates source or secrets; LangGraph checkpoint stores private context; build logs reveal tokens | Source/credential leakage | No ambient secrets, secret broker with narrow grants, checkpoint data classification/encryption/retention, log redaction, network egress allow-list, minimal context | Canary secret and private-file exfiltration tests |
| Denial of service | Agent loop, workflow fan-out, repeated retries, huge artifact, expensive model call or Kestra trigger storm | Queue exhaustion and cost runaway | Deadlines, attempt and duration budgets, max graph depth, concurrency quotas, cost ceilings, cancellation and kill switch | Infinite loop, fan-out and timeout budget tests |
| Elevation of privilege | Agent uses Docker socket, cloud metadata, inherited GitHub token or arbitrary shell to reach production | Critical unauthorized change | Rootless ephemeral sandbox, no Docker socket, seccomp/AppArmor, denied metadata routes, operation-scoped tokens, separate deploy principal, A3 hard deny | Workspace escape, metadata access, token scope escalation tests |

## 4. Critical engine-specific threats

### 4.1 Temporal

- Workflow nondeterminism from database, network, clock, random or LLM calls can break replay. Keep external I/O in Activities and version workflow changes.
- Activities may run more than once. Every side-effecting Activity must be idempotent and reconcile before retry.
- Workflow History is not the HACP Action Ledger. The HSO PostgreSQL transaction commits the Action claim/outbox before workflow start.
- A lost StartWorkflow response must be reconciled by stable Workflow ID, not handled by creating a second workflow.
- Restrict Temporal namespace, task queues, worker identity, API credentials and history access. Never expose workflow payloads containing secrets or unrestricted source data.

### 4.2 LangGraph

- Graph nodes may route to tools or subgraphs that exceed their declared purpose. Allow-list node tools and validate each tool call in HSO adapters.
- Checkpoint/state payloads may contain source code, prompts, user data or credential fragments. Minimize, classify, encrypt and expire them.
- Interrupt/resume is not GOV-01 approval. Only the signed HACP approval record can authorize dispatch.
- Graph output is untrusted proposal data. Validate schema, source references, evidence freshness and policy before accepting a Plan.

### 4.3 OpenHands

- Direct Agent Server execution on a host can expose the host filesystem/process context. Do not use direct-host execution for HACP tasks.
- Treat repository files, issue text, comments and web content as untrusted prompts. Prompt injection may request secret disclosure, scope expansion or malicious code.
- Use disposable workspace, rootless user, bounded CPU/memory/time, read-only base snapshot, restricted write paths, denied privileged mounts and default-deny egress.
- No GitHub write token is provided to the agent. HSO's separate adapter may create an approved draft artifact only in a later separately authorized Action.
- Destroy or quarantine workspaces after collection of a digest-verified patch and evidence.

### 4.4 Dagger

- A build step is arbitrary code execution inside a pipeline. Pin the pipeline definition, base images, modules and source tree.
- Separate caches by trust domain. Never let untrusted PR/agent cache content satisfy trusted release builds.
- Dagger's secret handling reduces accidental exposure in logs/filesystems/cache; it does not grant secret access permission or replace the HSO secret broker.
- SBOM and provenance are evidence inputs, not automatic license approval or vulnerability acceptance.

### 4.5 Kestra OSS

- Official Kestra hardening documentation states that default Worker Controller ↔ Worker gRPC is plaintext and unauthenticated; a reachable controller port can permit a process to register as a worker, receive tasks and interact with encrypted secret material. OSS basic authentication adds shared credentials but does not encrypt transport.
- Therefore, deny remote/distributed OSS workers in P0.5 unless an independently verified encrypted private overlay and worker authentication are in place. A colocated single-process pilot is the default safe option.
- Do not use Enterprise-only worker-group selectors, TLS/mTLS or JWT worker identity as assumed OSS controls.
- Separate Kestra persistence and service identity from the HSO Action Ledger. Kestra is a child execution engine only.

## 5. Abuse cases and mandatory defenses

1. **Prompt injection attempts scope expansion:** the model requests changing workflow permissions or writing to protected paths. HSO validates every tool call against the immutable envelope; blocked request produces an audit record and no side effect.
2. **Stale approval reused after a rebase:** approval is bound to exact Action ID, operation, target, base/head SHA, scope, Plan/policy/evidence digests, expiry and nonce. Any change invalidates it.
3. **Duplicate retry after lost receipt:** query Temporal and child engine by stable external correlation; if uniqueness cannot be proven, mark OUTCOME_UNKNOWN and quarantine.
4. **Agent claims tests passed without real execution:** Dagger must return actual test report and pipeline digests; HSO independently reads the evidence and source target.
5. **Worker attempts lateral movement:** network policy blocks all non-allow-listed destinations; no metadata route, peer database access or control-plane credential is present.
6. **Artifact/cache poisoning:** compute source and artifact digests, partition cache by trust level, rerun critical validation with an isolated cache.
7. **Approval UX or graph pause mistaken for consent:** dispatch remains blocked until HACP records a signed GOV-01 Approval and consumes its nonce.
8. **Engine outage or partial state:** HSO canonical Action remains RUNNING/OUTCOME_UNKNOWN/RECOVERY_REQUIRED based on evidence; the engine cannot close the Action.

## 6. Security gates before pilot

- S0-S5 identity and authority mapping accepted.
- Signed short-lived workload credentials with audience, Action ID, Plan digest, allowed operations, target, expiry and token ID.
- Credentials are not forwarded to the agent unless individually authorized by a separate policy decision; the pilot uses no production credentials.
- Network egress deny-by-default, including cloud metadata/link-local routes.
- Rootless ephemeral workspace and worker containers; no host Docker socket or privileged mount.
- Seccomp/AppArmor or equivalent isolation profile and resource quotas.
- Temporal namespace/queue access separated from HSO database service identity.
- LangGraph checkpoint persistence, tenant/Action separation, retention and access controls tested.
- Dagger cache isolation, secret redaction and SBOM/license scanning tested.
- Kestra worker channel encryption/authentication evidence or colocated single-process profile.
- Audit append-only behavior and independent evidence verification.
- Kill switch and revocation tested against running and queued activities.

## 7. Residual risks

- Agent-generated code can be logically malicious even when sandboxed. Independent review, tests, scanners and exact repository scope remain necessary.
- Model providers may process sensitive prompts; provider data handling must be reviewed before real private source context is supplied.
- Upstream releases and transitive dependencies change; source pins and vulnerability/licensing scans must be refreshed.
- A private overlay reduces network exposure but is not proof of worker-level authorization; identity and revocation still require tests.
- No design removes all uncertainty from distributed side effects. OUTCOME_UNKNOWN and quarantine are mandatory states, not defects to hide.

## 8. Acceptance ownership

HSO Security/Verifier owns security evidence acceptance. HSAR owns source/capability identity records. The HACP policy engine owns allow/deny decisions. GOV-01 alone approves consequential exact-scope Actions. An engine, agent, CI pipeline or workflow pause cannot self-accept its own controls.
