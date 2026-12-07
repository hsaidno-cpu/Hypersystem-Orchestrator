# HSO Sentinel — Security Assurance Orchestrator

**Plugin:** [HSO Sentinel](https://chatgpt.com/plugins/plugins_6b16eccd49888191976e00484061647f)  
**Plugin ID:** `plugins_6b16eccd49888191976e00484061647f`  
**Platform release:** `0.1.1` · `pluginrel_6b16eea153e88191a1755d37abe0431d` · USER / PRIVATE  
**HSO registration:** `PROPOSED_REGISTRATION`  
**Implementation:** `PARTIALLY_IMPLEMENTED` · **Verification:** `PARTIAL`

HSO Sentinel is a governed security-assurance specialist pack and bounded local CLI for HSMART–HSO. It supplies specialist workflows for source assurance, read-only repository security checks, AI-agent/MCP security assessment, evidence-integrity verification and HACP-governed handoff.

It is not a second HSO control plane. HACP remains authoritative for operational Action records, policy decisions, dispatch, approval validation and closure. GOV-01 remains the only human approval authority. EFR/Evidence Generator produces evidence; Sentinel's verifier is a separate integrity/binding check; an independent evaluator assesses semantic claims.

## Source snapshot

The complete 30-file source snapshot is encoded as multipart Base64 files in this directory. Reconstruct and verify it from the repository root:

```bash
bash scripts/assemble-hso-sentinel-source.sh
```

Expected archive SHA-256:

```text
f9012187d29a7300912c774f242c829cefffb70ca6c3c837e01e1a1b377c710f
```

The script writes `proposals/hso-sentinel/source-package-v0.1.1.tar.gz`, verifies the digest, and validates the gzip/tar structure. The archive's internal root folder is `hso-sentinel/`.

## Included specialists

1. `sentinel-orchestrator` — intake, decomposition and planning-only specialist routing.
2. `source-assurance` — repository identity, license/provenance and source-integrity review.
3. `vulnerability-scanner` — bounded local, read-only static repository baseline.
4. `ai-agent-security` — prompt/data boundary, RAG, tool invocation and agent permission assessment.
5. `evidence-verifier` — artifact digest and external scope/target/action binding checks.
6. `governed-execution` — HACP handoff contract, approval and execution boundaries.

## Runtime boundary

The current local CLI exposes `plan`, `scan` and `verify`. It does not provide a remote MCP endpoint, DAST/SCA/CVE engine, exploit execution, fuzzing, host auto-discovery or HACP dispatch. It does not merge, deploy, provision credentials or mutate policies. The planner emits plans only.

## Upstream provenance

Claude-Red is pinned as a methodology/discovery reference at `6196ba7464662de34e8744d359f175d1a7bca530`. Its upstream skill files were not copied verbatim; the six HSO-specific skills were authored for this package. Any future verbatim reuse requires file-level author, source, license and redistribution-rights review.

## Registration boundary

This is a proposal snapshot in `proposals/hso-sentinel/`. It is absent from the active plugin catalog and HSAR registered state. The canonical child repository is not identified. Host indexing, MCP/HACP connection, source/package parity, exact-PR-head CI evidence and GOV-01 approval remain outstanding.