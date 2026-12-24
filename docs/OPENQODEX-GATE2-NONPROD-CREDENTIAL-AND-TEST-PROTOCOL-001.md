# HSO-EAA-GATE2-NONPROD-CREDENTIAL-AND-TEST-PROTOCOL-001

**Record ID:** HSO-EAA-GATE2-NONPROD-CREDENTIAL-AND-TEST-PROTOCOL-001  
**Version:** 0.1.1-DRAFT  
**Date:** 24 December 2026  
**Evaluation:** HSO-EAA-CANDIDATE-OPENQODEX-001  
**Gate:** 2 — issue #645 staged-review live regression  
**State:** PREPARED / WAITING_FOR_OWNER_SECRET_AND_WORKFLOW_MERGE

## 1. Purpose

Prepare a controlled, repeatable test of the reported OpenQodex issue #645 scenario using:

- OpenQodex `0.31.1`, source commit `60e05b23d08b56926b1a5711b94f6bcc56840f75`;
- Claude Code `2.1.355`;
- three isolated staged-review attempts;
- a 144-file synthetic Git change;
- a large unchanged synthetic corpus to trigger Claude Code's session-local spooled tool output;
- verification of a successful Read event whose trace is classified as `own: true` for the same session;
- a complete review receipt, zero missing ranges, zero unrelated outside reads, and SHA-256 receipts for the complete attempt bundle.

No real repository content, production code, production data, or real credentials are included in the fixture.

## 2. Credential boundary

The workflow expects one GitHub Actions **environment secret**:

- Environment: `openqodex-eaa-nonprod`
- Secret name: `ANTHROPIC_API_KEY_NONPROD`
- Runtime variable passed only to Claude Code: `ANTHROPIC_API_KEY`

The value is not accepted as a workflow input, checked into Git, written into Notion, emitted into logs, or included in evidence artifacts.

### Owner provisioning procedure

1. Create a separate non-production Anthropic Console workspace or equivalent isolated API-key scope. Do not reuse a production organization/master key.
2. Create a dedicated API key for this regression test and apply the lowest practical spending cap/budget alert. The test may make multiple staged-review model calls per attempt.
3. In the HSO repository, open **Settings → Environments** and create `openqodex-eaa-nonprod`.
4. Add environment secret `ANTHROPIC_API_KEY_NONPROD` directly in that environment's Secrets section. Paste the key into GitHub's secret field, not into source code, Notion, issue comments, logs or chat.
5. Where repository policy allows, configure the environment to require an authorized reviewer before a job can consume the secret.
6. Do not create a repository-wide secret if the environment-scoped secret is available.

**Provisioning status:** NOT_PROVISIONED_OR_VERIFIED_BY_THIS_AUTOMATION. The connected GitHub integration exposes repository content and Actions read/re-run operations but no GitHub Actions Secrets write operation. No Anthropic API credential was supplied to this execution context, and no credential was invented or substituted. The repository owner must create the value in Anthropic Console and add it directly to GitHub's environment secret store.

## 3. Workflow and repository changes

Prepared in [HSO PR #124](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/124):

- `.github/workflows/openqodex-issue645-gate2-live-regression.yml`
- `tools/openqodex_issue645_fixture.py`
- this protocol document.

The live-review workflow uses `workflow_dispatch` only. It is deliberately not triggered by `pull_request`, `pull_request_target`, `push`, or fork events. It uses read-only repository permissions, `persist-credentials: false`, a dedicated GitHub environment, an explicit non-production spend confirmation, and three matrix attempts with `max-parallel: 1`.

A `workflow_dispatch` workflow must be present on the repository's default branch before GitHub will offer it for manual dispatch. PR #124 remains DRAFT / OPEN / UNMERGED. Therefore the workflow cannot run until the owner has reviewed and merged the PR. No merge was performed as part of this preparation.

## 4. Fixture design

Each attempt generates a fresh local Git repository in the ephemeral runner:

- a baseline commit containing `fixtures/spool-data.txt`;
- 4,096 synthetic marker lines in that unchanged file, with no secrets;
- exactly 144 changed Python source files in the next commit;
- one small changed trigger unit, `src/000_spool_trigger.py`;
- 143 ordinary, harmless changed modules;
- an external reviewer-instructions file directing only the unit containing the trigger file to issue one large Grep against the unchanged corpus, then read the exact session-local `tool-results` path Claude Code reports.

The corpus is deliberately large enough to provoke tool-output spooling. Whether Claude Code actually spools and reads it is not assumed. The validator requires evidence in `trace.json`; absence of the same-session spool read is INCONCLUSIVE, not a pass. A same-attempt `tool-results` path under the isolated `CLAUDE_CONFIG_DIR` that appears in outside reads is explicitly classified as FAIL, not INCONCLUSIVE.

The three attempts use separate fixture repositories, Claude configuration directories and OpenQodex home directories. The matrix runs sequentially so no attempt shares a Claude session or checkpoint with another.

## 5. Required evidence per attempt

Each attempt uploads a separate artifact (30-day retention), including:

- `report.json` and `report.md`;
- `trace.json`, `submission.json`, `usage.json`, `reviewer.json`;
- `units.json`, `rounds.json`, `verdicts.json` when emitted by OpenQodex;
- review stdout/stderr after the Anthropic API key value is redacted;
- the exact fixture base/head SHA and changed-path digest;
- Claude Code and OpenQodex package version output and npm package integrity/tarball provenance;
- `eaa-test-manifest.json`, with the exact successful same-session tool-results path/session ID, completion receipt, coverage, examined/unfinished files, missing ranges, outside reads, and SHA-256/byte-length entries for every other artifact file.

The authentication-status JSON and Claude configuration directory are stored outside the artifact tree. They are not uploaded. The actual secret value is neither copied into the artifact nor written in a manifest.

## 6. Per-attempt acceptance

An attempt is **PASS** only when all conditions hold:

1. The installed CLI reports Claude Code `2.1.355`.
2. OpenQodex runs `0.31.1` in explicit staged mode with reviewer `claude`.
3. The 144-file fixture and its exact base/head are recorded.
4. The trace contains a successful `Read` event on a session-local `tool-results` file, with `own: true` and an identifiable session ID. That classification is the evidence that the read belongs to the same session that generated the output.
5. The completion status is `complete` or `complete_blocking`, and there are zero missing ranges, zero unfinished files, and zero unrelated outside reads.
6. The report, trace, submission, usage, reviewer receipt and staged units manifest exist.
7. Every file in the attempt bundle (except the manifest itself) has a SHA-256 and byte length recorded in the manifest; the GitHub artifact digest independently covers the uploaded ZIP.

An attempt is **INCONCLUSIVE** when no own-session tool-results read is observed. An attempt is **FAIL** when the same-session read is misclassified, a successful same-session read cannot be proven, the review is incomplete, any changed range remains unexamined, or an unrelated outside read is accepted.

A test that merely completes without a spool read does not reproduce issue #645 and cannot pass Gate 2.

## 7. Run procedure after provisioning and merge

1. Confirm the environment `openqodex-eaa-nonprod` contains `ANTHROPIC_API_KEY_NONPROD`.
2. Confirm PR #124 has been merged to `main` and the workflow is available under GitHub Actions.
3. Open **Actions → OpenQodex issue 645 live staged-review regression → Run workflow**.
4. Select the default branch (`main`), set `confirm_nonprod_spend` to true, and start the workflow.
5. Inspect all three attempt summaries and download all three immutable artifacts.
6. Accept Gate 2 only if all three attempts independently satisfy every PASS condition. Keep any failed/inconclusive run and its artifact as evidence; do not rerun over or discard it.

## 8. Current status and safety limits

- Workflow source prepared in PR #124; not yet merged.
- Environment secret: not provisioned or verified by this automation; the connected GitHub integration exposes no secret-write or secret-presence operation.
- Live Claude Code invocation: not run.
- Three staged-review attempts: pending.
- Gate 2: **BLOCKED / OWNER_SECRET_AND_WORKFLOW_MERGE_REQUIRED**.
- No adapter integration, Action Ledger binding, independent CP-07 acceptance, lifecycle promotion, deployment authority, or `VERIFIED`/`HOST_VERIFIED` claim is implied.

The owner must provision the secret directly through GitHub's environment settings. Once the workflow is merged and the secret exists, the workflow itself performs the three attempts and uploads evidence without requiring the credential to pass through this conversation.


The manual-review workflow path is `.github/workflows/openqodex-issue645-gate2-live-regression.yml`. The 144-file fixture smoke test without credentials is executed by `.github/workflows/openqodex-candidate-pilot.yml`; the manual live-review workflow remains `workflow_dispatch` only.


## 9. Verified no-credential preflight evidence (24 December 2026)

The ordinary candidate pilot now compiles and runs the fixture generator without any Claude credential, then resolves the exact Claude Code CLI package without authenticating or calling the model.

Latest fully completed evidence at the time of this record:

- PR #124 head: \`0291f9ad94eddee00eb8f513ee1a3dada42b5029\`.
- Candidate pilot: [run 51498495427](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/51498495427), conclusion SUCCESS.
- Fixture smoke: Python validator syntax PASS; exactly 144 changed files; 4,096 synthetic records; corpus 860,160 bytes; base/head Git objects verified.
- Claude CLI package: \`@anthropic-ai/claude-code@2.1.355\` resolved by \`npx\`; executable version output was \`2.1.355 (Claude Code)\`; npm package integrity/tarball provenance was captured.
- No API key was supplied to this smoke step; no authentication and no model call occurred.
- OpenQodex candidate pilot also completed scanner-only review and Code Graph build with AI review OFF.
- Evidence artifact: [17732717114](https://api.github.com/repos/hsaidno-cpu/Hypersystem-Orchestrator/actions/artifacts/17732717114), 10,648 bytes, digest \`sha256:aa73c3051d4224582bc8ec558a9711bdc7f8a05be365d94638e06ef389bce6dc\`.
- Artifact integrity: 10/10 files matched the manifest's SHA-256 and byte lengths, zero mismatches.
- Scanner findings: two low Bandit candidates B404/B603 in the fixed, shell-free Git subprocess calls; see [Harness Scanner Adjudication](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/0291f9ad94eddee00eb8f513ee1a3dada42b5029/docs/OPENQODEX-HARNESS-SCANNER-ADJUDICATION-001.md). Actionlint, Zizmor, Semgrep, Gitleaks, Ruff and OSV-Scanner each retained zero candidates.

This proves the CLI package and fixture preflight work without a secret. It does **not** prove that the Claude API key exists, that \`claude auth status\` will pass, that any staged review has run, or that a spool read was triggered. The live three-attempt test remains unexecuted.
