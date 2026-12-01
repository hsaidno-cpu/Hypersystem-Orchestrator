---
name: ecosystem-audit
description: Audit an HSO or other software repository for architecture boundaries, canonical source authority, plugin provenance, governance, distribution readiness, security risks and verifiable evidence. Use when the user asks for a repository or ecosystem audit.
---

# HSO Ecosystem Audit

## Objective

Produce an evidence-backed audit of the repository in the active workspace. Treat the checked-out files and command output as the source of truth. Do not infer missing implementation, release, CI, host-activation or runtime evidence.

## Operating procedure

1. **Establish the target.**
   - Identify the repository root, current branch, exact HEAD commit and working-tree state using available Git tools.
   - Determine whether the target is an ecosystem/control-plane repository, a canonical plugin source repository, a deployment repository or a consumer project.
   - Do not assume a repository is a canonical source merely because its name contains "plugin", "orchestrator" or "marketplace".

2. **Map the architecture.**
   - Identify root modules, runtime entrypoints, package manifests, skills, agents, hooks, MCP servers, API contracts, scripts, tests, CI workflows and release metadata.
   - Draw the ownership boundary between the parent ecosystem and independently versioned child packages.
   - Locate source pointers, submodules, vendored copies and instruction snapshots. Distinguish each one.

3. **Verify provenance and distribution eligibility.**
   - For every package in scope, record canonical repository, exact pinned commit, version authority, source/snapshot status, license and redistribution evidence.
   - Treat private packages, incomplete candidates, legacy redirects and instruction snapshots according to their recorded restrictions.
   - Do not copy or publish private instruction bodies, secrets, environment files, credentials or uncleared third-party material.
   - A manifest, catalog row, submodule pointer or snapshot is not proof that a package is installable.

4. **Audit governance and execution evidence.**
   - Separate architecture proposal, implemented code, static validation, CI execution, host installation, runtime invocation and production deployment.
   - Record exact command, target SHA, result and artifact/log reference for every claimed test.
   - Keep unknown, not-run and blocked states explicit.
   - For consequential repository changes, identify the accountable approver and the exact change scope. Do not merge, deploy, publish, alter credentials or increase autonomy without explicit approval.

5. **Analyze risks.**
   - Check identity collisions, duplicate ownership, dependency cycles, path traversal, unpinned sources, license ambiguity, secret leakage, over-broad permissions, unsafe hooks, unverified MCP endpoints and stale evidence.
   - Prioritize findings by severity, likelihood, affected boundary and reversibility.
   - Separate observed facts from inference and recommendations.

## Required output

Return:

1. **Target identity:** repository, branch, exact HEAD and working-tree status.
2. **Architecture map:** major layers and ownership boundaries.
3. **Evidence inventory:** path/line, commit, command output or CI artifact.
4. **Findings:** severity, observed evidence, impact and recommended repair.
5. **Readiness matrix:** source, license, package, adapter, host activation, runtime and release state.
6. **Next strategic action:** one bounded action with an explicit acceptance test.

## Guardrails

- Never report a command as executed unless it was actually run and its output was inspected.
- Never turn "present" into "verified", "registered" into "installable", "installed" into "authorized", or "CI pass" into "runtime verified".
- Never modify files during an audit unless the user separately requests implementation.
- Prefer narrow, reversible changes with tests over repository-wide rewrites.
