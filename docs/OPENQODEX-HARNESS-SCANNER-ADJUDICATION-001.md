# HSO-EAA-HARNESS-SCANNER-ADJUDICATION-001

**Record ID:** HSO-EAA-HARNESS-SCANNER-ADJUDICATION-001  
**Version:** 1.0.0  
**Date:** 24 December 2026  
**Scope:** New issue 645 regression harness in HSO PR #124  
**Disposition:** 2 low-severity Bandit observations reviewed; accepted as controlled test-harness subprocess use, with no suppression directive.

## 1. Evidence provenance

- Repository: `hsaidno-cpu/Hypersystem-Orchestrator`
- PR #124 head at scan: `8e7da84d884b73a08992884037b8a377c8767c02`
- Candidate pilot run: [51498228903](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/51498228903)
- Job: `159150218101`, conclusion SUCCESS.
- Evidence artifact: [17732251707](https://api.github.com/repos/hsaidno-cpu/Hypersystem-Orchestrator/actions/artifacts/17732251707)
- Artifact size: 10,605 bytes.
- Artifact digest: `sha256:84eb0ae46aabb51483de96343b12579f393a9036a2f5d11e7585e6864834c96c`.
- Scan target: candidate PR head `8e7da84d884b73a08992884037b8a377c8767c02`, with the scanner-only action and Code Graph pilot completing successfully.
- OpenQodex package: 0.31.1, source pin `60e05b23d08b56926b1a5711b94f6bcc56840f75`.

The scan reported two retained low-severity candidates and no other retained scanner candidates on this snapshot. Actionlint, Zizmor, Semgrep, Gitleaks, Ruff and OSV-Scanner reported zero retained candidates. The scan report verdict `passed` is not being used to erase the two Bandit observations.

## 2. Candidate adjudication

| Candidate | Scanner | Location | Severity | Verdict |
| --- | --- | --- | --- | --- |
| c1 | Bandit `B404` | `tools/openqodex_issue645_fixture.py:10` | Low | CONTEXTUAL_NONDEFECT — controlled subprocess import |
| c2 | Bandit `B603` | `tools/openqodex_issue645_fixture.py:21` | Low | CONTEXTUAL_NONDEFECT — fixed Git argv; no shell |

### c1 — B404

The fixture generator imports Python's `subprocess` module to create a disposable Git repository and obtain its base/head commit identities. The import itself is not a vulnerability. It is required to invoke Git as a local process, and is not used to start a shell, network client, or arbitrary command interpreter.

### c2 — B603

The only call site in the helper is `subprocess.run(command, ...)`. The `command` list is built exclusively by the local `git(*parts)` helper as `["git", *parts]`. The only Git subcommands in the generator are fixed in source: `init`, `config`, `add`, `commit`, `rev-parse`, and `diff`. SHA values and file paths are passed as ordinary argv elements, not interpolated into shell code. `subprocess.run` uses its default `shell=False`, sets `check=True`, and scopes execution to the disposable fixture repository via `cwd`.

There is no call to `shell=True`, `os.system`, PowerShell, Bash, or a user-provided executable. The fixture is created in a fresh runner-temporary directory; no remote Git repository is cloned or contacted by this helper. The harness does not consume untrusted source code as a command.

**Decision:** retain both observations in the evidence record as generic Bandit warnings. They are accepted for this isolated test harness because the actual process boundary is fixed and shell-free. No `# nosec` or `# noqa` suppression was added.

## 3. Other scanner dispositions

At the same PR snapshot:

- Actionlint: 0 retained candidates.
- Zizmor: 0 retained candidates.
- Semgrep: 0 retained candidates.
- Gitleaks: 0 retained candidates.
- Ruff: 0 retained candidates.
- OSV-Scanner: 0 retained candidates.

The previous candidate pilot action-tag findings have since been remediated in the PR branch by pinning:
- `actions/checkout` to `11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2);
- `actions/setup-node` to `49933ea5288caeca8642d1e84afbd3f7d6820020` (v4.4.0).

The checkout step retains `persist-credentials: false`.

These dispositions are scoped to the inspected PR snapshot and the candidate pilot's scanner coverage. They do not establish broad benchmark reproducibility or OpenQodex component acceptance.

## 4. Gate and lifecycle impact

This record reviews only the new HSO issue 645 harness code. It does not change Gate 2's substantive status.

- Gate 1: PASS — five original scanner records adjudicated.
- Gate 2: BLOCKED — awaiting owner-provisioned non-production Anthropic key, PR merge, and three live Claude Code 2.1.355 staged-review attempts.
- No live AI review has been executed.
- No Adapter, Action Ledger binding, CP-07 acceptance, `VERIFIED`, or `HOST_VERIFIED` promotion is implied.

The two low-severity Bandit observations are retained as accepted contextual findings, not silently dropped.


## 5. Re-scan on latest PR #124 head (24 December 2026)

The harness and workflow were scanned again after the action SHA pins, the Claude Code 2.1.355 no-credential package smoke, and the final workflow separation changes.

- PR #124 head: `0291f9ad94eddee00eb8f513ee1a3dada42b5029`.
- Candidate pilot: [run 51498495427](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/51498495427), job `159151084372`, conclusion SUCCESS.
- Evidence artifact: [17732717114](https://api.github.com/repos/hsaidno-cpu/Hypersystem-Orchestrator/actions/artifacts/17732717114), 10,648 bytes.
- Artifact digest: `sha256:aa73c3051d4224582bc8ec558a9711bdc7f8a05be365d94638e06ef389bce6dc`.
- Internal manifest file list: 10 evidence files; independently checked 10/10 SHA-256 and byte lengths, zero mismatches.
- Scan JSON: two candidate records, `trailOmitted=0`; both are the same low-severity Bandit observations c1/c2 from Section 2.
- Actionlint 1.7.7: `rawCount=0, keptCount=0`.
- Zizmor 1.30.1: `rawCount=0, keptCount=0`.
- Semgrep 1.94.0: `rawCount=0, keptCount=0`.
- Gitleaks 8.21.2: `rawCount=0, keptCount=0`.
- Ruff 0.17.3: `rawCount=0, keptCount=0`.
- OSV-Scanner 2.6.0: `rawCount=0, keptCount=0`.
- Bandit 1.9.4: `B404` and `B603`, both retained and adjudicated in Section 2.

The latest scan therefore supports the same contextual verdict for both Bandit records. It also confirms the previous action-tag findings no longer appear after the pilot's checkout/setup-node actions were pinned to full commit SHAs. The scanner report verdict is `passed`, but the two low-level candidate records remain visible in the JSON and this adjudication; they are not suppressed.

### No-credential CLI smoke test

On the prior pilot head `eb8a339b383a84c1ced9b82b21bd5f2524ab7efd`, run [51498357749](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/51498357749) also resolved the exact `@anthropic-ai/claude-code@2.1.355` package through `npx` and printed `2.1.355 (Claude Code)`. It did not authenticate, invoke Claude's model, or require an Anthropic API key. This verifies CLI/package resolution only; it is not a live AI review or issue #645 acceptance.

The latest scanner re-scan does not change the substantive Gate 2 status: the live Claude reviewer test still requires owner-provisioned non-production credentials and an explicitly run three-attempt workflow.
