# HSO-EAA-GATE2-ISSUE645-REPRODUCTION-001

**Record ID:** HSO-EAA-GATE2-ISSUE645-REPRODUCTION-001  
**Version:** 0.1.0-DRAFT  
**Date:** 24 December 2026  
**Evaluation:** HSO-EAA-CANDIDATE-OPENQODEX-001  
**Gate:** 2 — staged AI review / issue #645  
**Disposition:** BLOCKED — static fix path present; live reproduction on Claude Code 2.1.355 not completed

## 1. Upstream issue state

[OpenQodex issue #645](https://github.com/openqodex/openqodex/issues/645) remains OPEN. It was created on 22 December 2026 and has no maintainer comments or linked resolution recorded in the issue response.

The reported combination is OpenQodex 0.31.0 and Claude Code 2.1.355. In large staged reviews, Claude Code saves an oversized tool result under its own session's `tool-results/` directory and then reads that file. OpenQodex reports the read as outside the frozen review snapshot and marks the staged review incomplete. The report describes two observations on a 144-file change.

This record tests the target release 0.31.1, not 0.31.0.

## 2. Inspection of the exact 0.31.1 source pin

OpenQodex 0.31.1 is pinned to source commit `60e05b23d08b56926b1a5711b94f6bcc56840f75`.

The 0.31.1 source contains an explicit exception for the reviewer's own output, but a direct tag-to-tag comparison shows that the relevant implementation is unchanged from 0.31.0. These Git blob SHAs are identical across both tags: `trace.ts` = `b270ee046d06b61a2c7d95f68b81d382d4539ab2`; `claude.ts` = `67b885a5ce8abbb01d261c416e2f82af37cbb163`; `completion.ts` = `3e6d5b800d4e209971339c6865b315d05403af4a`; `total-review.test.ts` = `8846609d8affd8c4667f40929582a83f878439d4`; `internal-reviewer-drivers.md` = `968e535168881744dcb193e9de88d06bac73a1cb`. Therefore 0.31.1 introduces no change in this specific path-classification/test mechanism relative to the reported 0.31.0 baseline. The same-session exception is a pre-existing intended behavior; it is not evidence that issue #645 was fixed.

The implementation details at 0.31.1 are:

- [`packages/review/src/agents/trace.ts`](https://github.com/openqodex/openqodex/blob/60e05b23d08b56926b1a5711b94f6bcc56840f75/packages/review/src/agents/trace.ts), blob `b270ee046d06b61a2c7d95f68b81d382d4539ab2`, defines `OwnFiles = { configDir, sessionId }` and recognizes only the same session's path under `projects/<encoded snapshot>/<sessionId>/tool-results`.
- The same file's `savedOutput` and `classify` logic attach `own: true` only when the path matches the configured home, snapshot-derived project name, exact session ID, and `tool-results` path. Another session, another project, a look-alike path, or a linked path does not qualify.
- [`packages/core/src/completion.ts`](https://github.com/openqodex/openqodex/blob/60e05b23d08b56926b1a5711b94f6bcc56840f75/packages/core/src/completion.ts) defines `outsideSnapshot(t)` as `t.inside !== true && t.own !== true`; a correctly identified same-session output read is therefore excluded from the outside-snapshot failure condition.
- [`docs/internal-reviewer-drivers.md`](https://github.com/openqodex/openqodex/blob/60e05b23d08b56926b1a5711b94f6bcc56840f75/docs/internal-reviewer-drivers.md) describes this same-session allowance and keeps all other configuration-folder reads outside the boundary.

**Static source conclusion:** the intended same-session path exception exists, but the affected files are byte-for-byte the same between 0.31.0 and 0.31.1. The issue may involve an interaction with Claude Code 2.1.355's actual stream/path behavior that the existing test fixture does not cover. No fix delta can be attributed to 0.31.1 from these files. This is not a verified fix.

## 3. Existing upstream test coverage and its limit

The exact pinned source contains a relevant end-to-end CLI test:

[`packages/cli/test/total-review.test.ts`](https://github.com/openqodex/openqodex/blob/60e05b23d08b56926b1a5711b94f6bcc56840f75/packages/cli/test/total-review.test.ts#L596-L688), blob `8846609d8affd8c4667f40929582a83f878439d4`, test group 35.

It replays a recorded real Claude Code 2.1.296 stream:

1. A read of the same session's `tool-results` file is refused by `dontAsk`; the run completes with no missing coverage and no outside reads.
2. A refused read from another session remains recorded as an outside read.
3. A successful/served read from another session fails with an outside-snapshot error.

The test demonstrates that 0.31.1 distinguishes the current session's path from other sessions' data. However, it **does not execute the exact issue #645 condition**: a successful read of the same session's spooled file. The recorded fixture is from Claude Code 2.1.296, not 2.1.355.

The pinned `packages/cli/test/claude-stream.test.ts` also contains stream/cleanup tests based on earlier Claude Code behavior; it is not a live 2.1.355 staged-review run.

### Remaining regression-test gap

Add an explicit same-session successful-read fixture:

- same exact `CLAUDE_CONFIG_DIR`, encoded snapshot name and `session_id` as the `init` event;
- tool result stored under that session's `tool-results/<tool-call-id>.txt`;
- Read event points to that exact file and returns content successfully (`is_error` absent/false);
- trace entry must be marked `own: true`;
- review completion must not report `boundary_breach` or outside-snapshot failure;
- same file path with another session ID must still fail when the read succeeds.

This fixture is necessary to close a coverage gap, but it still does not replace a live run using the reported Claude Code version.

## 4. Live test readiness

The connected execution environment has Node.js 22.16.0 but has no `claude`, `codex`, or `openqodex` executable available. No authenticated Claude reviewer session or non-production Anthropic API credential is available to this evaluation run. No AI review has been invoked against HSO.

The workflow runs used for Gate 1 explicitly set `review: off`; they cannot be repurposed as evidence of AI review.

A valid live test needs a dedicated, non-production reviewer credential configured by the repository owner as a GitHub Actions secret (do not paste the secret into source control, Notion or a chat message). The test must expose no unrelated secrets to the reviewer and must send only a disposable review fixture to the provider.

## 5. Required live reproduction protocol

Use OpenQodex 0.31.1 at the exact source pin and Claude Code 2.1.355. Run at least three independent staged-review attempts against a disposable 144-file fixture (or a demonstrably equivalent fixture that produces an oversized tool result and a Claude-authored spool read). Each run must preserve:

- base/head/tree SHA and a digest of the frozen review snapshot;
- OpenQodex package/source SHA and Claude Code version;
- reviewer identity/model/provider and effective non-secret configuration digest;
- `init` session ID, exact tool-use path, and the matching tool-result event;
- `trace.json`, `report.json`, `submission.json`, `usage.json`, and the final completion receipt, with SHA-256 digests;
- review status, reason code, missing ranges, outside reads, sessions/turns, runtime, token usage and cost;
- whether the reviewer actually read the spooled result and whether that read was classified as `own: true`.

**Pass:** all three runs complete; every own-session spool read is correctly marked/accepted; no unexamined range remains; no unrelated outside read is accepted; and all receipts/artifacts are complete and digest-bound.

**Fail:** any run is incomplete because of its own spooled output, or any unrelated/other-session read is accepted. A test that never triggers a spool read is inconclusive, not a pass.

## 6. Gate 2 disposition

| Evidence item | Result |
| --- | --- |
| Issue #645 current state | OPEN; no upstream resolution confirmation |
| 0.31.1 same-session path exception | PRESENT in exact pinned source |
| Boundary logic | Same-session own output excluded; all other outside paths remain rejected |
| Existing test with recorded real Claude stream | PASS for Claude Code 2.1.296 refused same-session read and outside-session controls |
| Same-session successful spool read fixture | NOT COVERED by the located upstream test |
| Live Claude Code 2.1.355 staged review | NOT RUN |
| Three-repeat HSO reproduction | NOT RUN |
| AI reviewer credential/runtime | UNAVAILABLE in this evaluation environment |

**Gate 2: BLOCKED / LIVE_REVIEWER_REQUIRED.** The source inspection makes a fix plausible, but the exact issue #645 scenario has not been reproduced on OpenQodex 0.31.1 with Claude Code 2.1.355. Do not mark Gate 2 PASS or advance to Gate 3 until the live test completes.

No Action Ledger binding, runtime integration, adapter promotion, `VERIFIED`/`HOST_VERIFIED` transition, merge or deploy is authorized by this record.
