# HSO Sentinel — Registration & Acceptance Checklist

**Status:** `PROPOSED_REGISTRATION`  
**Package:** `0.1.1`  
**Platform:** `USER / PRIVATE`  
**Base HSO main:** `bab0665e817487f68274cb6dc93b15be6bef9440`

## Current disposition

HSO Sentinel is a proposal/source snapshot in `proposals/hso-sentinel/`. It is deliberately absent from `catalog/plugins.json`, `catalog/plugin-descriptor-registry.json`, active distribution records and HSAR registered state. The canonical child repository has not been created or identified. A GOV-01-approved parent-repository exception is an alternative, not an assumption.

## Gate matrix

| Gate | Current state | Evidence required |
|---|---|---|
| Source identity | PARTIAL | Canonical child repo or approved exception; immutable source commit |
| Rights and provenance | PARTIAL | Per-file source/author/license review before any upstream-derived content reuse |
| Plugin identity | CREATED_PRIVATE | Plugin Creator metadata and file inventory read-back |
| Source/package parity | NOT_COMPARED | Complete platform archive read-back and file-by-file parity |
| Static tests | PASS_LOCAL | Repeat on exact PR head in GitHub Actions and preserve run receipt |
| Runtime capability | PARTIAL_LOCAL | Isolated host installation/invocation receipt |
| MCP/HACP adapter | NOT_PROVIDED | Versioned endpoint, AuthN/AuthZ, HACP contracts, replay/nonce and negative tests |
| Evidence verification | PARTIAL_LOCAL | Trusted verifier identity, trust root, signature/attestation policy, independent read-back and tamper tests |
| HSAR | NOT_REGISTERED | Accepted superhead descriptor and Evidence-Bound Capability evidence |
| Catalog/distribution | NOT_ADDED / BLOCKED | HSO PDS gates, source/release/parity, host invocation and GOV-01 approval |
| Governance | GOV-01 REQUIRED | Approval bound to exact PR head SHA, operation, scope digest, policy revision, expiry and nonce |

## Non-negotiable boundaries

1. HACP remains the single HSO operational control plane. Sentinel is not a second Action Ledger, policy engine, approval service or closure authority.
2. GOV-01 remains the sole human approval authority for consequential operations.
3. EFR/Evidence Generator creates the canonical evidence package. Sentinel Verifier performs a separate integrity/binding check only. An independent evaluator assesses semantic claims.
4. PRE/RPEDS retains roadmap/milestone authority. Sentinel cannot mutate roadmap stages or turn a claim into verified capability.
5. The baseline scanner is local/read-only static analysis. No remote probing, exploit execution, fuzzing, credential extraction, exfiltration, merge, deployment, credential or policy mutation.
6. The verifier may report `INTEGRITY_VERIFIED` only for artifact digests and external scope/target/action bindings. That is not semantic security validation, identity authentication or capability acceptance.

## Required work packages

1. **HSO-SEN-WP-01 — Canonical Source & Rights Freeze:** establish child repo or approved parent-repository exception and immutable source identity.
2. **HSO-SEN-WP-02 — Package/Source Parity:** read back private Plugin Creator archive and compare every file to canonical source.
3. **HSO-SEN-WP-03 — CI & Runtime Verification:** exact PR-head tests, installation, CLI invocation, negative paths and deterministic artifacts.
4. **HSO-SEN-WP-04 — HACP Adapter Contract:** design read-only/evidence-submit adapter; HACP retains Action, policy, dispatch and approval. No dispatch endpoint until separately authorized.
5. **HSO-SEN-WP-05 — Independent Evaluation:** assess rules, false-positive rates, coverage and verifier limitations.
6. **HSO-SEN-WP-06 — Registration Approval:** update HSO catalog/HSAR only after evidence and explicit GOV-01 approval.

## References

- [Claude-Red](https://github.com/SnailSploit/Claude-Red) — methodology reference pinned to `6196ba7464662de34e8744d359f175d1a7bca530`.
- [HSO repository](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator)
- [Private HSO Sentinel plugin](https://chatgpt.com/plugins/plugins_6b16eccd49888191976e00484061647f)

## v0.2.0 — executable skill expansion

- [x] Plugin Creator private release updated to v0.2.0.
- [x] Nine HSO-authored defensive capability skills added as real `SKILL.md` components.
- [x] `claude-red-knowledge-base` added as a source-intake and ZERO WASTE transformation router.
- [x] Master orchestrator routing updated to invoke the new skill set.
- [x] Each priority skill records upstream file path, pinned commit, and Git blob object ID.
- [ ] Complete 79-file provenance/rights register remains open (WP-01).
- [ ] Remaining 70 source candidates are not yet transformed into HSO-authored skill files.
- [ ] Plugin archive/source exact parity remains NOT_COMPARED (WP-02).
- [ ] MCP endpoint, HACP connection/worker dispatch, DAST, comprehensive SCA/CVE, and semantic evaluator remain not implemented or not evidenced.
- [ ] HSAR and active catalog registration remain NOT_REGISTERED / NOT_ADDED pending WP-06 and GOV-01.
