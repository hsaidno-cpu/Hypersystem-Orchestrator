# HSO Sentinel — private platform source pointer

- Plugin: HSO Sentinel
- Plugin key: `hso-sentinel`
- Plugin Creator ID: `plugins_6b16eccd49888191976e00484061647f`
- Plugin URL: https://chatgpt.com/plugins/plugins_6b16eccd49888191976e00484061647f
- Scope / discoverability: USER / PRIVATE
- Package version: `0.2.0`
- Current release ID: `pluginrel_6b17079791c48191bce9341a8892575f`
- Submitted local Plugin Creator ZIP SHA-256: `931fe303df447283f822134999fbeea8b2401387114f003aeca6b41131daee32`
- HSO source archive path (after reconstruction): `proposals/hso-sentinel/source-package-v0.1.1.tar.gz`
- HSO source archive SHA-256: `f9012187d29a7300912c774f242c829cefffb70ca6c3c837e01e1a1b377c710f`
- Instruction snapshot SHA-256: `48bcd3495bfc8c41d70b18f6694d7032152da14cc541ef51378a63124f55d0ba`
- Capture date: 2026-12-08
- Canonical child Git repository: `NOT_IDENTIFIED`
- HSO integration path: `proposals/hso-sentinel/` (proposal snapshot only)
- Plugin source/package parity: `NOT_COMPARED`
- Host indexing / invocation: `NOT_VERIFIED`
- HACP / MCP connection: `NOT_CONNECTED` / `NOT_PROVIDED`

## Provenance boundary

Claude-Red (https://github.com/SnailSploit/Claude-Red) is pinned as a methodology/discovery reference at commit `6196ba7464662de34e8744d359f175d1a7bca530`. HSO Sentinel contains HSO-specific skills authored for this package; the 79 upstream skill files were not copied verbatim. Any future verbatim reuse must undergo per-file source, author, license and redistribution-rights review.

The two ZIP digests identify the exact local Plugin Creator upload and the exact HSO source archive bytes. They are not signed platform attestations. Plugin Creator file inventory/content read-back was performed, but complete byte-for-byte source parity against the stored host archive remains `NOT_COMPARED`.

## Registration boundary

This pointer is metadata only. It does not create a canonical child repository, register an active catalog record, install a host adapter, enable MCP, connect HACP, grant execution permissions, or authorize autonomous dispatch. Keep the package in `PROPOSED_REGISTRATION` until all HSO PDS, source/rights, CI, host-invocation and GOV-01 gates are satisfied.

## v0.2.0 skill source

The current private Plugin Creator release is v0.2.0 (`pluginrel_6b17079791c48191bce9341a8892575f`). Its six core skills remain, with nine new HSO-authored defensive capability skills plus the `claude-red-knowledge-base` router. The source-of-record `SKILL.md` files are stored under `proposals/hso-sentinel/skills/` in this PR branch, and the current plugin manifest is mirrored at `proposals/hso-sentinel/plugin.json`.

The previous `source-package-v0.1.1.tar.gz` digest identifies the historical v0.1.1 archive only. It is not the v0.2.0 source archive. The v0.2.0 full package/source archive reconstruction and exact source-to-platform parity remain WP-02 work.
