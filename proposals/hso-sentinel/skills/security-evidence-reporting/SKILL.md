---
name: security-evidence-reporting
description: Use when producing, reviewing, or standardizing security findings and assurance reports with severity rationale, reproducible evidence, scope, limitations, redaction, chain of custody, remediation tracking, retesting, and audit-ready output.
---

# Security Evidence & Reporting
## Mission

Turn verified observations into a technically reproducible, decision-useful security report. Preserve chain of custody, provenance, uncertainty, limitations, and separation between evidence generation, integrity verification, and semantic evaluation.

## Required finding structure

Each finding must include:

- Stable finding ID and rule/test ID.
- Title, category, severity, confidence, and risk rationale.
- Exact target, repository, branch/ref, commit SHA, asset, environment, and scope digest.
- Affected file/endpoint/resource and minimal redacted evidence.
- Observation, expected behavior, actual behavior, and reproduction conditions.
- Impact statement with assumptions and affected assets.
- Source references, scanner/tool/runtime version, timestamp, and evidence artifact IDs/digests.
- False-positive considerations, counterevidence, and limitations.
- Remediation, owner role, priority, and regression test.
- Retest evidence and final disposition.

## Reporting workflow

1. Freeze the report scope and list assets, excluded paths, test window, and authorization basis.
2. Normalize findings without merging distinct root causes. Preserve duplicates as links to a canonical finding only when the evidence supports the relationship.
3. Validate severity using a declared model such as CVSS 3.1/4.0 where applicable. Record the complete vector and rationale; do not invent a numeric score.
4. Separate observed fact, inferred impact, threat scenario, and unverified assumption.
5. Redact secrets, personal data, tenant identifiers, customer content, and exploit details that are not required for remediation.
6. Hash artifacts and write an immutable manifest with byte length, media type, source revision, generation identity, and timestamps.
7. Keep generator receipt, integrity-verifier receipt, and independent evaluator decision as separate records.
8. Record scope changes, retest history, remediation state, and accepted residual risk.
9. Produce audience-specific executive and technical summaries without changing the underlying facts.
10. Export to machine-readable JSON/CSV and human-readable Markdown, HTML, DOCX, or PDF only when the relevant generation tooling is actually available.

## Required outputs

A finding register, executive summary, technical appendix, evidence manifest, source-to-claim traceability matrix, limitations and assumptions, remediation tracker, retest plan, and audit references.

## Assurance limits

A well-formatted report is not proof of a vulnerability. Artifact hashing proves integrity only. Severity labels require a method. A remediation marked complete needs independent retest evidence. Preserve failed and inconclusive results rather than polishing them away.

## Upstream research lineage

- Methodology reference only: [offensive-reporting](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/utility/offensive-reporting/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `536c2dd0d422b0925bfe34ca834f03e47dca7e76`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
