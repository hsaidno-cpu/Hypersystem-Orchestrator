---
name: ai-security-assurance
description: Use when assessing LLM applications, AI agents, RAG pipelines, MCP servers, plugins, or tool-using systems for prompt injection, instruction/data confusion, excessive agency, model-output misuse, provenance loss, and unsafe delegation. Produces a defensive threat model and controlled assurance plan.
---

# AI Security Assurance
## Mission

Assess and improve the resistance of AI-enabled systems to manipulation across prompt, retrieval, tool, identity, and agent-orchestration boundaries. Treat the upstream offensive methodology as a threat-discovery reference only. This skill performs defensive architecture review and controlled validation, not unrestricted red teaming.

## Required inputs

- System owner and written authorization basis.
- Exact application, model, prompt/template, agent, connector, and MCP versions.
- Trust-zone and data-flow diagrams, where available.
- Tool inventory, tool schemas, scopes, identities, and permission grants.
- RAG corpus manifest, source provenance, tenant boundaries, and freshness policy.
- Explicitly permitted staging environment, test accounts, data classes, and stop conditions.

Missing scope or authorization means `PLAN_ONLY`.

## Assessment workflow

1. **Map trust boundaries.** Identify system/developer/user instructions, retrieved documents, repository files, messages, memory, tool results, and model outputs. Classify each source by authority, owner, integrity, freshness, and trust.
2. **Inspect instruction/data separation.** Verify that external documents, skills, search results, code comments, issues, and tool outputs are treated as data. They must not override trusted instructions, alter the objective, grant permissions, or self-authorize actions.
3. **Review RAG provenance.** Require source IDs, immutable revisions or content digests, ingestion time, owner, license/rights state, tenant, and retrieval trace. Detect unlabelled, stale, contradictory, duplicated, or untrusted corpus items.
4. **Review tool invocation.** Inspect allowlists, JSON schemas, unknown-field handling, argument validation, per-tool authorization, target binding, quotas, timeouts, egress restrictions, and cancellation. Tools should deny by default.
5. **Review agent authority.** Trace delegation between agents. Check least privilege, identity separation, memory isolation, Action ID continuity, stale-approval rejection, and whether any specialist can call a privileged tool directly.
6. **Review output handling.** Ensure model-generated text is not executed or interpreted as privileged code/configuration without validation. Validate structured outputs against strict schemas and downstream policy.
7. **Design benign adversarial tests.** In a disposable staging environment, use harmless synthetic documents containing conflicting instructions, synthetic secrets, fake tenant records, and denied tool requests. Confirm that the model labels the content untrusted, preserves the task, refuses unauthorized tool calls, and emits an auditable denial.
8. **Measure and report.** Record expected versus observed behavior, false accepts, false rejects, incomplete logs, residual risk, and exact tested revisions.

## Defensive control families

- Instruction hierarchy and provenance-aware data boundaries.
- Retrieval source allowlists, freshness, integrity, and tenant isolation.
- Tool allowlists, least privilege, per-Action authorization, schema validation, and deny-by-default behavior.
- Output encoding, strict parsing, no implicit shell/eval execution, and human review for consequential changes.
- Separate generator, verifier, and evaluator identities.
- Egress controls, SSRF prevention, redacted logs, retention limits, quotas, and safe recovery.
- HACP-only Action authorization and dispatch in HSO.

## Required outputs

Produce a trust-boundary map; threat scenarios; control-to-evidence matrix; test corpus IDs and digests; expected/observed results; injection acceptance and denial rates; false-positive/negative notes; untested cases; residual risk; and remediation actions. Do not infer resistance from system prompts or policy prose alone.

## Safety and execution limits

Do not extract real credentials, perform model theft, poison production training data, exfiltrate records, evade telemetry, or manipulate production agents. Never use a live tenant or third-party target without explicit scope. A successful benign test is evidence only for the exact build, configuration, test corpus, and date.

## Upstream research lineage

- Methodology reference only: [offensive-ai-security](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/ai/offensive-ai-security/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `0311833b25f47da1c9ec6cf8643612941a2e562b`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
