# Claude Code Adapter

**Adapter:** claude-code-marketplace  
**Package:** hso-ecosystem v0.1.0  
**Status:** Native marketplace and skills package implemented; host activation and skill invocation NOT_RUN.  
**Revision:** 1.0.0 — 30 November 2026.

## Purpose

Expose a small, useful HSO-native integration in Claude Code without converting the HSO parent repository into a monolithic child-plugin bundle.

The HSO repository owns the marketplace index and the adapter package. The canonical source repositories of child plugins remain independent. This adapter is not a production HSO runtime, a generic plugin dispatcher or an MCP gateway.

## Package topology

~~~text
Hypersystem-Orchestrator/
├── .claude-plugin/
│   └── marketplace.json
├── integrations/
│   └── claude-code/
│       ├── README.md
│       └── plugins/
│           └── hso-ecosystem/
│               ├── .claude-plugin/
│               │   └── plugin.json
│               ├── README.md
│               └── skills/
│                   ├── ecosystem-audit/
│                   │   └── SKILL.md
│                   └── plugin-adapter-design/
│                       └── SKILL.md
└── tools/
    └── validate_claude_marketplace.py
~~~

The marketplace source path is relative to the repository root: ./integrations/claude-code/plugins/hso-ecosystem. It contains no .. path traversal and does not reference any child submodule.

## Install

Using Claude Code CLI:

~~~bash
claude plugin marketplace add hsaidno-cpu/Hypersystem-Orchestrator
claude plugin install hso-ecosystem@hso-ecosystem-marketplace
claude plugin list
claude plugin details hso-ecosystem
~~~

From the session plugin UI, add the repository hsaidno-cpu/Hypersystem-Orchestrator as a marketplace, then install hso-ecosystem from hso-ecosystem-marketplace.

After installation, the plugin exposes:

- /hso-ecosystem:ecosystem-audit
- /hso-ecosystem:plugin-adapter-design

## Distribution boundary

The current package is deliberately skills-only:

- It does not include the 26 registered child-plugin portfolio records as installable packages.
- It does not copy content from plugin-instructions/ or private Plugin Creator packages.
- It does not fetch or execute child submodules.
- It declares no hooks, MCP servers, LSP servers, credentials or automatic host actions.
- It does not change the child package distribution registry or promote any child package's eligibility state.

The package itself is an HSO-authored ecosystem integration artifact. Its installability does not imply that any child product is installable, licensed for redistribution, enabled, authorized or runtime-available.

## Validation

Repository CI runs:

~~~bash
python tools/validate_claude_marketplace.py
~~~

This standard-library validator checks JSON syntax, required marketplace metadata, safe relative source paths, marketplace/manifest name parity, plugin metadata, skill frontmatter and skill file presence.

Run Claude Code's own validator separately:

~~~bash
claude plugin validate .
claude plugin validate ./integrations/claude-code/plugins/hso-ecosystem
~~~

These checks are different. Passing repository CI does not prove that the target Claude Code client accepts the marketplace, installs the plugin, loads its skills or invokes them correctly.

## Host acceptance gates

| Gate | Required evidence | Current state |
|---|---|---|
| A0 — Adapter structure | Marketplace/plugin manifests and component paths validated in CI | Implemented; CI pending on PR head |
| A1 — Package mapping | HSO ownership and package boundaries preserved | Implemented by static package layout |
| A2 — Auth and policy | No secrets, external services or automatic actions in this skills-only package | Static inspection only |
| A3 — Host activation | Named Claude Code version adds marketplace, installs and lists plugin | NOT_RUN |
| A4 — Skill invocation | Both namespaced skills invoked and outputs inspected | NOT_RUN |
| A5 — Lifecycle | Update, disable, uninstall and rollback exercised | NOT_RUN |
| A6 — Isolation | No child-plugin/private-source leakage or unintended execution | Static structural checks only; host isolation NOT_RUN |

Do not promote the Claude adapter to host_tested or runtime_verified until the corresponding host evidence is captured with exact client version, repository head, commands, results and receipts.

## Update and rollback

1. Update the adapter package on a dedicated branch.
2. Bump version in the plugin manifest for a released change.
3. Run the repository validator and Claude Code's own validator.
4. Install and invoke the package on a named Claude Code version.
5. Record the exact repository commit and evidence before updating the adapter status.

To disable or remove the plugin, use Claude Code's /plugin UI or the corresponding claude plugin uninstall hso-ecosystem command supported by the installed CLI. To detach the marketplace, use claude plugin marketplace remove hso-ecosystem-marketplace. Reinstall the previous reviewed repository revision to roll back package content; preserve the plugin's independent version history.
