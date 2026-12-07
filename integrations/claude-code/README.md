# HSO Claude Code Integration

This directory owns the HSO-specific Claude Code distribution adapter. It is intentionally separate from the child-plugin source submodules and the instruction snapshot vault.

- Marketplace index: ../../.claude-plugin/marketplace.json (repository root)
- Plugin package: plugins/hso-ecosystem/
- Architecture and install instructions: ../../docs/CLAUDE-CODE-ADAPTER.md

The package currently distributes two HSO-authored skills only. It does not bundle child plugins, private instructions, MCP servers, hooks, credentials or an executable HSO runtime.
