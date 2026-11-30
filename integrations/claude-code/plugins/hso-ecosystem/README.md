# HSO Ecosystem for Claude Code

A skills-only Claude Code plugin distributed through the HSO repository marketplace.

## Install

~~~bash
claude plugin marketplace add hsaidno-cpu/Hypersystem-Orchestrator
claude plugin install hso-ecosystem@hso-ecosystem-marketplace
~~~

Restart or reload the Claude Code session if the plugin does not appear immediately. Confirm installation:

~~~bash
claude plugin list
claude plugin details hso-ecosystem
~~~

## Skills

- /hso-ecosystem:ecosystem-audit
- /hso-ecosystem:plugin-adapter-design

## Scope

This package provides portable workflow instructions. It is not an MCP server, a remote HSO gateway, a child-plugin installer or a claim that any of the HSO portfolio plugins are host-activated. Child packages remain subject to their own canonical-source, license, artifact, compatibility and host-verification gates.

## Validate

From a checkout of the HSO repository:

~~~bash
claude plugin validate .
claude plugin validate ./integrations/claude-code/plugins/hso-ecosystem
~~~
