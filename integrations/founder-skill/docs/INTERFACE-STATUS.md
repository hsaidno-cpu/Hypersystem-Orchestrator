# Founder Skill — Interface Status

## Upstream surface

The upstream repository is a Claude Code plugin containing eleven `SKILL.md` definitions. Its README documents Claude-specific slash commands and Claude Code sub-agent use. Those host commands are not HSO interfaces.

Four Python scripts are present:

- `skills/founder-cfo/unit_economics.py`
- `skills/founder-consumer/panel.py`
- `skills/founder-pricing/van_westendorp.py`
- `skills/founder-plan/compile.py`

The upstream README states Python 3.8+ and no package installation requirement. The scripts and their CLI behavior have not yet been independently executed against this pinned source in the HSO task.

## HSO interface truth

| Interface | State | Reason |
|---|---|---|
| HSO plugin invocation | NOT_CONFIGURED | No HSO route or host receipt |
| HSO slash skill commands | NOT_PROVIDED | Claude command names are host-specific |
| HSO-owned CLI adapter | NOT_PROVIDED | No wrapper has been implemented |
| MCP server/tools | NOT_PROVIDED | No MCP server or tool schema in the source |
| HTTP API | NOT_PROVIDED | No HTTP service in the source |
| Python executors | SOURCE_PRESENT_NOT_RUN | Four scripts are present upstream; target tests are pending |
| Shared state contract | NOT_ADAPTED | Upstream writes a project-local `founder/` working directory |

Do not advertise any absent interface. A future HSO adapter must declare input/output schemas, working-directory scope, execution limits, data retention, untrusted-input handling, and evidence output.
