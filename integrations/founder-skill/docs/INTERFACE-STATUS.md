# Founder Skill — Interface Status

## Upstream surface

The upstream repository is a Claude Code plugin containing eleven `SKILL.md` definitions. Its README documents Claude-specific slash commands and Claude Code sub-agent use. Those host commands are not HSO interfaces.

Four Python executors are present:

- `skills/founder-cfo/unit_economics.py`
- `skills/founder-consumer/panel.py`
- `skills/founder-pricing/van_westendorp.py`
- `skills/founder-plan/compile.py`

The upstream README states Python 3.8+ and no package installation requirement. The source files have been inspected, but the five upstream test modules have not yet been executed against this exact pinned checkout in the current acceptance evidence.

## HSO adapter surface

| Interface | State | Reason |
|---|---|---|
| Provider-neutral adapter contract | IMPLEMENTED_IN_FEATURE_BRANCH | Stable input/output, provider boundary, provenance and receipt contract are present. |
| Python adapter library | IMPLEMENTED_IN_FEATURE_BRANCH | `integrations/founder-skill/adapter.py` implements skill routing and four allowlisted executor paths. |
| Provider interface | IMPLEMENTED | `SandboxProvider` protocol is independent of the provider implementation. |
| OCI backend | IMPLEMENTED_NOT_CONFIGURED | Requires a named engine, exact source checkout and digest-pinned runner image. |
| Scoped approval gate | IMPLEMENTED_FAIL_CLOSED | A trusted HACP verifier and an exact GOV-01 receipt are required; HACP verifier is not connected. |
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
