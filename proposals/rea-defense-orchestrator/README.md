# HSO REA Defense Orchestrator — Registration Proposal

**Proposed identity:** `hso-rea-defense-orchestrator`  
**Package version:** `0.1.0`  
**Proposed role:** defensive software/artifact hardening Superhead under HSO, with identity/evidence lineage maintained by HSAR.  
**Status:** PROPOSED ONLY. This proposal does not add a live catalog identity, activate runtime dispatch, or authorize distribution.

## Purpose

Assess owner-authorized projects for reverse-engineering exposure and generate compatibility-conscious defensive controls: artifact inventory, secret-exposure findings, format-specific hardening guidance, SHA-256 integrity baselines, optional Ed25519 manifest signatures, inert canary fixtures, resource governance, MCP handoff, and verification.

## Ownership boundaries

- **HSO** owns intake, route arbitration, policy, dependencies, approvals, and ecosystem evidence lifecycle.
- **HSAR** owns identity, system anatomy/evidence lineage, and capability registry.
- **A.S.F.R.E.E** may supply a technical forensic dossier; REA Defense owns defensive artifact controls, not arbitrary third-party reconstruction.
- **SKILL ANALYZER** supplies general analytical methodology.
- **Evaluator Team** independently evaluates mitigation plans and evidence.
- **SDO** remains the sole source-code engineering/write owner for accepted implementation changes.
- **Plugin Agent Orchestrator** retains agent-product/runtime ownership; REA Defense does not attack or disrupt external agents.

Recommended handoff:

`HSO intake → HSAR evidence baseline → A.S.F.R.E.E dossier (when needed) → REA Defense assessment/plan → Evaluator Team review → SDO implementation → CI/runtime verification → HSAR evidence update`

## Security boundary

This is defensive tooling for software the operator owns or is authorized to assess. It does not drain third-party tokens, consume external compute budgets, create remote denial-of-service, exfiltrate data, or install destructive anti-analysis behavior. The safe alternative is bounded local resource use, local MCP rate limiting, inert canaries, owner-controlled DLP/SIEM observation, and evidence-based response.

## Implementation snapshot

The companion package provides a TypeScript CLI, MCP stdio server, an MCP prompt named `harden_software_against_rea`, agent skill/command instructions, README, CI workflow, and regression tests. Current local checks: 12/12 tests passed; strict source type-check passed with ambient external-package stubs. Full dependency-backed build and MCP Inspector run remain unverified because npm registry DNS was unavailable in the build environment. See the verification note in the companion package.

The scanner classifies common output directories, ASAR, WASM, SQLite, model artifacts, source maps, JS/CSS/HTML/compressed bundles, and likely credential patterns. It does not currently extract ASAR, parse SQLite rows, disassemble WASM, deserialize weights, or rewrite application binaries. Protection writes only a manifest, plan report, and inert synthetic canaries outside the deployable output tree where project-root detection permits. Application-owned smoke/integration tests remain mandatory.

## Registration gate

Do not add this identity to `catalog/plugins.json` yet. No canonical child source repository, Plugin Creator identity, release ID, package/source parity evidence, or host activation evidence has been established. Those are prerequisites, not fields to invent. See `registration-checklist.md`.
