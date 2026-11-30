---
name: plugin-adapter-design
description: Design or implement a host-specific adapter for an existing plugin ecosystem, including Claude Code plugin manifests and marketplaces, while preserving canonical source, licensing, identity and governance boundaries.
---

# HSO Plugin Adapter Design

## Objective

Translate an independently maintained plugin package into a specific host's native extension format without flattening the ecosystem's source ownership, versioning, permissions or release lifecycle.

## First classify the repository

Before proposing files, decide whether the target is:

- **Ecosystem marketplace:** indexes plugins and points to their source locations.
- **Canonical plugin source:** owns one plugin's implementation, skills, references, tests and release history.
- **Host adapter package:** translates selected capabilities to one host's component model.
- **Runtime gateway:** performs authenticated discovery and invocation. A marketplace or skill package is not a runtime gateway.

For HSO, preserve the rule: one plugin, one independent canonical source repository; one central ecosystem repository for catalog, architecture, governance and distribution policy.

## Claude Code packaging rules

When the target is Claude Code:

1. Put the marketplace index at <marketplace-root>/.claude-plugin/marketplace.json.
2. Give the marketplace a unique non-reserved name, a non-empty owner, and a plugins array.
3. For a plugin stored inside the marketplace repository, use a source path relative to the marketplace root. Start it with ./; do not use ...
4. Put the plugin manifest at <plugin-root>/.claude-plugin/plugin.json.
5. Keep skills/, agents/, hooks/, .mcp.json and other components at the plugin root, not inside .claude-plugin/.
6. Keep the marketplace entry name identical to the plugin manifest name.
7. Validate both roots with claude plugin validate, then test marketplace addition, installation, listing and real component invocation in the target Claude Code version.

## HSO source and rights boundaries

- The HSO parent repository is a catalog/governance/control-plane source, not a blanket license to redistribute every child plugin.
- Do not turn plugin-instructions/ snapshots into release packages.
- Do not copy private Plugin Creator instructions or private child-repository content into a public marketplace.
- Do not bundle a child plugin until its canonical source, immutable commit, version/content parity, license/redistribution rights, package artifact, dependencies and target-host adapter have passed their respective gates.
- Keep the host adapter package separate from the child plugin catalog. An installable HSO helper skill does not make the child catalog installable.
- Prefer native skills for reusable procedural guidance. Add hooks, agents, MCP servers or executable code only when they provide a real capability, are necessary for the target, and have explicit permission/security tests.

## Implementation sequence

1. Inspect current repository state and active changes. Do not overwrite open PR work or change the default branch directly.
2. Write the host capability map and the smallest viable package layout.
3. Add manifests and components only for capabilities whose content and rights are verified.
4. Add a structural validator for manifest syntax, entry/manifest identity, source-path containment, component existence and private-source exclusions.
5. Add CI validation. Keep host activation and runtime invocation as NOT_RUN until tested in the actual host.
6. Document exact install, update, disable, uninstall and rollback commands.
7. Produce a diff, exact head SHA, validation output, residual risks and a GOV-01 decision packet.

## Required change packet

Include:

- target repository, branch and base/head SHA;
- exact files and scope digest;
- marketplace and plugin identifiers;
- source/rights decisions and excluded packages;
- structural, CI and host test results, each labeled separately;
- update/rollback procedure;
- unresolved blockers and one recommended next action.

Do not merge, deploy, publish, provision credentials or increase autonomy without explicit GOV-01 approval bound to the exact action, target, operation, base/head SHA, scope/digest, CI evidence, expiry and nonce.
