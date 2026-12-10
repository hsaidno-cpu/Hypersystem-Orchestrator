# HSO Sentinel v0.2.0 — source change record

- Plugin ID: `plugins_6b16eccd49888191976e00484061647f`
- Plugin release: `pluginrel_6b17079791c48191bce9341a8892575f`
- Version: `0.2.0`
- Scope: `USER / PRIVATE`
- Upstream methodology pin: `SnailSploit/Claude-Red@6196ba7464662de34e8744d359f175d1a7bca530`

## Implemented skill files

The six core skills are retained. Nine HSO-authored defensive capability skills were added: `ai-security-assurance`, `supply-chain-assurance`, `cicd-pipeline-assurance`, `api-security-assurance`, `api-abuse-assurance`, `cloud-security-assurance`, `security-evidence-reporting`, `vulnerability-research-assurance`, `fuzzing-assurance`.

The `claude-red-knowledge-base` router was added for the 79-skill external source collection. The master orchestrator was updated to route requests into the new skill set.

## Source treatment

The nine new skills cite their upstream source file, exact commit, and Git blob object ID. They are HSO-authored defensive reconstructions; upstream skill bodies have not been copied verbatim. The 79-source corpus remains external and untrusted pending per-file provenance and rights review. Seventy candidate files have not yet been converted into HSO skill modules.

## Explicitly not claimed

This skill expansion does not implement the MCP endpoint, remote HACP connection, HACP worker dispatch, DAST engine, comprehensive SCA/CVE service, exploit engine, or semantic finding verifier. The plugin package/source parity check remains open. HSAR and active catalog registration remain inactive pending WP-01–WP-06 and GOV-01.
