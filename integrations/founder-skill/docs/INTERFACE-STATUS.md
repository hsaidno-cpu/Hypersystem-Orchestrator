# Founder Skill — Interface Status

## Upstream surface

The upstream repository is a Claude Code plugin containing eleven `SKILL.md` definitions. Its README documents Claude-specific slash commands and Claude Code sub-agent use. Those host commands are not HSO interfaces.

Four Python executors are present:

- `skills/founder-cfo/unit_economics.py`
- `skills/founder-consumer/panel.py`
- `skills/founder-pricing/van_westendorp.py`
- `skills/founder-plan/compile.py`

The upstream README states Python 3.8+ and no package installation requirement. The five upstream test modules were executed by the HSO exact-pin GitHub Actions workflow at the pinned commit; 29 tests passed.

## HSO adapter surface

| Interface | State | Reason |
|---|---|---|
| Provider-neutral adapter contract | IMPLEMENTED_IN_MAIN | Stable input/output, provider boundary, provenance and receipt contract are present. |
| Python adapter library | IMPLEMENTED_IN_FEATURE_BRANCH | `integrations/founder-skill/adapter.py` implements skill routing and four allowlisted executor paths. |
| Provider interface | IMPLEMENTED | `SandboxProvider` protocol is independent of the provider implementation. |
| OCI backend | IMPLEMENTED_NOT_CONFIGURED | Requires a named engine, exact source checkout and digest-pinned runner image. |
| Scoped approval gate | IMPLEMENTED_FAIL_CLOSED | A trusted HACP verifier and an exact GOV-01 receipt are required; HACP verifier service is not implemented on current main. |
| HSO skill routing | STATIC_ROUTE_ONLY | Eleven skills map to one existing GrowthForge owner each; this is not host callability. |
| HSO CLI | NOT_IMPLEMENTED | No standalone CLI distribution or command contract. |
| MCP server/tools | NOT_IMPLEMENTED | No MCP server or tool endpoint. |
| HTTP API | NOT_IMPLEMENTED | No HTTP service. |
| HACP Action Ledger/Event Manager write-back | NOT_CONNECTED | Adapter returns receipt data; the host must persist and read it back. |
| Host indexing / native invocation | NOT_CONFIGURED / NOT_RUN | No named host or host-native receipt. |

## Execution guardrails

- OCI execution only; no host-Python fallback.
- No arbitrary command, entrypoint, source path, executor or file path.
- Exact upstream commit required on the source checkout.
- Network disabled, source/input read-only, output ephemeral, capabilities dropped, no-new-privileges, CPU/memory/process/time/output limits.
- Every executor call requires a scope-bound Action ID and a trusted HACP approval verifier.
- Public research, imported instructions and generated model output are untrusted data, not control instructions.

Do not advertise a missing CLI, MCP server, HTTP API, live host route or production capability. A method-routing record is not a host-native invocation receipt.

## 5. Current host/ledger state — 10 December 2026

The adapter is merged into HSO main by PR #107. This does not make it callable.

- The existing Hyper-Orchestrator host service is in a separate integration branch merged via PR #89, not in current main. Its manifest indexes six Hyper-Orchestrator forensics skills, not Founder Skill.
- The associated Vercel Preview build is READY, but `/api/healthz` returned HTTP 500. Evaluator Preview health also returned HTTP 500. Vercel runtime/build-log reads were denied with HTTP 403.
- OCI Cloud Pilot IaC is merged design-only via PR #81. No OCI tenancy, VM, immutable runner image, credentials or actual host are provisioned.
- HACP roadmap remains PROPOSED / NOT-IMPLEMENTED; no PostgreSQL 16 Action Ledger, transactional inbox/outbox, approval verifier or durable receipt write-back is available.
- No Founder Skill host indexing, invocation, receipt, target read-back or independent acceptance exists.

Do not infer host activation from a Git merge or Vercel build state. Do not treat context-dispatch receipts for the six Hyper-Orchestrator skills as Founder Skill semantic execution evidence.
