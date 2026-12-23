# OpenQodex Candidate Evaluation

**Document ID:** HSO-EAA-CANDIDATE-OPENQODEX-001  
**Version:** 0.1.0-DRAFT  
**Status:** CANDIDATE / TECHNICAL EVALUATION IN PROGRESS / NOT INTEGRATED  
**Evaluation date:** 23 December 2026  
**Owning system:** HSO.HACP (proposed engineering assurance adapter owner)  
**Canonical component identity:** openqodex-external-engineering-assurance-engine  
**Source repository:** https://github.com/openqodex/openqodex  
**Pinned source:** openqodex 0.31.1 → commit 60e05b23d08b56926b1a5711b94f6bcc56840f75

> This is a bounded technical evaluation record. It does not authorize runtime integration, protected merge, deployment, credential provisioning, ruleset changes, database migration, autonomy escalation, or GOV-01 approval. Candidate registration is not implementation, acceptance, or verification.

## 1. Purpose and classification

OpenQodex is evaluated as an **EXTERNAL_ENGINEERING_ASSURANCE_ENGINE**. Its bounded role is to provide:
- file-scoped static/security scanners;
- AI-assisted code review when a separately authorized reviewer service is available;
- local code-graph and change-impact queries;
- evidence-checked findings and machine-readable reports.

It is not an HSO control plane, Action Ledger, capability registry, policy engine, approval service, execution orchestrator, independent host verifier, or release authority.

The candidate is recorded in catalog/engineering-components.json and docs/ENGINEERING-COMPONENT-REGISTRY.md. It is intentionally not added as a peer engine to the five selected HACP P0.5 execution components (Temporal, LangGraph, OpenHands, Dagger, Kestra). It complements rather than replaces Dagger's reproducible pipeline and HSO CP-07.

## 2. Source identity and provenance

| Item | Observed value |
|---|---|
| Repository | https://github.com/openqodex/openqodex |
| Version | 0.31.1 |
| Release tag | openqodex@0.31.1 |
| Exact commit | 60e05b23d08b56926b1a5711b94f6bcc56840f75 |
| Commit signature | Valid signature on the commit |
| Annotated tag signature | Unsigned; do not rely on the tag as a signed attestation |
| Upstream CI run | [51289330398](https://github.com/openqodex/openqodex/actions/runs/51289330398), success, exact commit |
| Upstream Release run | [51289330933](https://github.com/openqodex/openqodex/actions/runs/51289330933), success, exact commit |
| Upstream release PR | [#636](https://github.com/openqodex/openqodex/pull/636), merged 23 December 2026 |

The upstream CI run reports full gate success on macOS and Ubuntu and a scanner-only benchmark smoke/trend job. The release run reports the published-package comparison, clean scanner preinstallation and full platform gates passing. These results establish upstream evidence only. They do not establish HSO compatibility or host acceptance.

Pin the full commit SHA in any future workflow. Do not use a moving branch or an unsigned version tag as the sole provenance anchor.

## 3. HSO baseline and compatibility

HSO main baseline inspected:
- commit: ae34ec58eab118afccdebd8859ba4956310fd8ad;
- inspection date: 23 December 2026;
- tree: 684 entries, not truncated.

Approximate source-file inventory from the exact HSO tree:

| Extension | Files | OpenQodex Code Graph |
|---|---:|---|
| Python | 72 | Supported |
| TypeScript | 44 | Supported |
| TSX | 14 | Supported |
| Rust | 3 | Not supported |
| SQL | 30 | Not supported by Code Graph |
| YAML/YML | 19 | Not parsed as source-code graph |
| JSON | 118 | Not parsed as source-code graph |
| Shell | 3 | Not parsed as source-code graph |

OpenQodex Code Graph supports TypeScript, TSX, JavaScript, Python, Go, Ruby and Java. It deliberately reports unsupported/unread languages rather than pretending to have complete coverage. HSO therefore cannot receive a whole-repository-complete graph claim: Rust and SQL source are outside the graph's supported language set, while configuration and documentation are not semantic call graphs.

The 22 built-in scanners have different applicability from the graph. Relevant HSO scanner categories include Python, JavaScript/TypeScript, SQL, shell, GitHub Actions, Terraform and selected infrastructure manifests. Scanner selection is file/project scoped. A scanner's category name must not be interpreted as universal coverage of that category. Examples: Trivy is invoked for configuration misconfiguration checks in this toolchain, and OSV-Scanner analyzes supported lockfiles rather than every dependency declaration.

No full HSO scan or graph build had run at the time of this document's creation. The candidate-pilot workflow in this branch is intended to produce the first exact-head HSO scanner-only and graph-build receipts; it does not execute an AI review.

## 4. Mandatory risk verification

| Control question | Observed result | Candidate disposition |
|---|---|---|
| Incomplete review | Upstream issue #645 remains open. It reports staged review becoming incomplete when Claude Code reads its own spooled tool-results file (reproduced on 0.31.0). No 0.31.1 fix confirmation or HSO reproduction is available. | BLOCKED |
| Local hook fail-closed? | In the pinned current source, a matching incomplete receipt returns decision=abstain and the message says it does not block. This path precedes the block_on_severity denial branch. | BLOCKED for mandatory local gate |
| Language coverage | Python/TypeScript/TSX in HSO are supported by graph; 3 Rust and 30 SQL files are not. Other config/docs formats are not graph code. | PARTIAL |
| Benchmark reproducibility | Published 98.0% issue recall was measured on 0.15.0 on 27 October 2026, not 0.31.1. Current upstream scanner-only CI benchmark is not an AI review recall/precision result. | BLOCKED |

### 4.1 Incomplete review

Evidence:
- [OpenQodex issue #645](https://github.com/openqodex/openqodex/issues/645), updated 22 December 2026.
- Reported on OpenQodex 0.31.0 and Claude Code 2.1.355; two staged-review reproductions on a 144-file change.
- Review was stopped because the reviewer read a tool output spooled under its own Claude Code session directory and the read crossed the review snapshot boundary.

Acceptance test required:
1. Use exact OpenQodex 0.31.1 commit pin.
2. Run staged review on a disposable HSO fixture with a reviewer process separate from the coding agent.
3. Include a deterministic large-output fixture that causes tool output spooling.
4. Require review-status=complete, a complete coverage receipt, zero unexamined ranges and valid artifact digests.
5. Repeat at least three times and retain every receipt, logs and report hash.
6. Any incomplete/unavailable reviewer result must fail the candidate acceptance check.

Until that test passes, AI-review capability remains blocked.

### 4.2 Local pre-push hook is not an enforcement boundary

Current source inspected:
- packages/core/src/push-gate.ts at the pinned OpenQodex source.
- packages/cli/src/commands/hook.ts at the pinned source.
- [Issue #282](https://github.com/openqodex/openqodex/issues/282).

The current checkPush function returns abstain for a matching incomplete receipt and explicitly says "so it does not block", before the branch that denies an unreviewed change when block_on_severity is configured. Therefore, the local pre-push hook cannot be the mandatory fail-closed HSO acceptance gate.

The GitHub Action's review=required mode is a more appropriate candidate: its documented behavior fails the job unless the review completes or there is nothing to review. However, the actual AI-review path has not yet been tested in HSO. The HSO pilot workflow deliberately uses review=off and no model credential; it validates scanner execution and graph coverage only.

Required future test:
- Trigger a controlled non-production PR with a real supported reviewer and narrowly scoped secret.
- Confirm reviewed=true, review-status=complete and exact head SHA.
- Inject reviewer unavailable, timeout and incomplete results; each must fail the required job.
- Ensure branch protection requires that exact check.
- Ensure config is read from the base commit, not the PR head.
- Never accept a green auto or scanner-only run as proof of AI review.

### 4.3 Language and graph coverage

OpenQodex graph has a useful feature: its answer includes certainty tiers and explicit floors/unknowns. A zero-caller result on a floor is not proof that a symbol is unused. HSO adapter must preserve these fields rather than normalize them into an unqualified "impact clear" result.

For HSO, coverage is necessarily partial:
- Python: 72 source files.
- TypeScript: 44.
- TSX: 14.
- Rust: 3 not supported by graph.
- SQL: 30 not supported by graph.
- YAML/YML, JSON and Markdown are configuration or documentation, not semantic source graph inputs.

The acceptance policy must separately record scanner applicability and graph applicability. A complete scan does not make the Code Graph complete; a successful graph build does not prove every language is represented. Any unread-language floor or unresolved unknown must be preserved in the receipt.

### 4.4 Benchmark reproducibility

The published planted-bug result of 150/153 issues found (98.0%) belongs to OpenQodex 0.15.0, Claude Opus 5.5, three repeats, on 27 October 2026. The reported precision lower bound was 84.4% for one scoring configuration (upper bound 100% while unresolved findings remained); another configuration gave 84.1% lower bound. This does not establish 0.31.1 performance, all-model performance, or real-world review accuracy.

Required benchmark reproduction on the exact 0.31.1 source pin:
- freeze dataset revision and source bundle hashes;
- freeze scoring rules and evaluator version;
- disclose reviewer/model/provider and settings;
- run planted-bug, clean-change and false-positive cases with at least three repeats;
- calculate issue recall, location recall, precision lower/upper bounds, clean rate, runtime and cost;
- include A/A noise or equivalent run-to-run variance;
- independently adjudicate every finding and unresolved item;
- retain raw reports, JSON outputs, scoring transcript and SHA-256 hashes.

Do not convert a CI green light or scanner-only benchmark into an AI review benchmark claim.

## 5. Privacy, license and operating requirements

- OpenQodex CLI requires Node.js 22 or newer.
- Built-in scanners run locally, but AI review sends the review brief and code read by the reviewer to the configured model service. --offline does not make AI review local/offline.
- Anonymous usage telemetry is sent to PostHog unless disabled using the documented opt-out.
- The repository root is Apache-2.0. Recursive dependency, nested-package, bundled-asset and path-level license closure has not been independently completed for HSO.
- Upstream scanner documentation identifies Brakeman as non-open-source. It must not be implicitly accepted under an all-FLOSS profile.
- GitHub Action currently documents Anthropic-key handling and logged-in Codex runner paths; issue #566 tracks support for arbitrary API-key providers. Provider neutrality is not established.
- Side-by-side reporting issue #536 remains a separate concern. Avoid side-by-side reviewer mode in the first HSO pilot.

Sources:
- https://github.com/openqodex/openqodex/blob/60e05b23d08b56926b1a5711b94f6bcc56840f75/docs/privacy.md
- https://github.com/openqodex/openqodex/blob/60e05b23d08b56926b1a5711b94f6bcc56840f75/docs/scanners.md
- https://github.com/openqodex/openqodex/blob/60e05b23d08b56926b1a5711b94f6bcc56840f75/docs/github-action.md
- https://github.com/openqodex/openqodex/issues/207
- https://github.com/openqodex/openqodex/issues/536
- https://github.com/openqodex/openqodex/issues/566

## 6. Proposed HSO integration boundary

Proposed adapter identity: HSO-EAA / OpenQodex Adapter.

The adapter is a translator/evidence normalizer only. It may:
- request a scan or review for one immutable repository snapshot;
- invoke code-graph queries for the same pinned source tree;
- gather scanner, graph, review and report artifacts;
- normalize results into a versioned EAA evidence envelope.

It may not:
- create or mutate HSO policy or approval;
- dispatch engineering changes;
- update Action business status;
- approve its own findings;
- assign VERIFIED, HOST_VERIFIED or CLOSED;
- merge, deploy, release, change credentials or rulesets.

Minimum EAA evidence binding:
- HSO Action ID and Plan revision;
- target repository identity;
- exact base SHA and exact head SHA;
- source tree and diff SHA-256 digests;
- OpenQodex commit pin and package version;
- project config and reviewer-policy digests;
- scanner inventory/version/status;
- graph generation, status, unread-language floor and unknown counts;
- AI review status, reviewer/model identity and completion/coverage record;
- report.json, report.md, report.html and SARIF digests when generated;
- GitHub Actions run ID and exact head SHA;
- independent CP-07 read-back and acceptance result.

Missing, stale, mismatched, incomplete or untrusted fields must prevent evidence normalization to an accepted result.

## 7. Bounded HSO pilot

The pilot added in this candidate branch is intentionally non-gating:
1. checkout the exact HSO pull-request snapshot with full git history;
2. run OpenQodex GitHub Action in scanner-only mode (review=off, no model key);
3. pin the action to the exact source commit and package to version 0.31.1;
4. build a fresh local Code Graph on the HSO source tree;
5. capture graph status and graph capabilities;
6. do not upload SARIF, mutate source code, merge, deploy, or connect to production.

This pilot can establish scanner startup/applicability and real HSO Code Graph coverage/unknowns. It cannot clear incomplete AI review, local hook fail-open, benchmark reproduction or CP-07 acceptance.

## 8. Acceptance gates and disposition

| Gate | Requirement | Current state |
|---|---|---|
| G1 | Source identity and exact commit pin | PASS |
| G2 | Upstream exact-head CI provenance | PASS |
| G3 | Recursive license/dependency/SBOM review | PARTIAL |
| G4 | HSO graph-language coverage and unknown-floor capture | PARTIAL; pilot pending |
| G5 | HSO scanner applicability and execution receipt | PARTIAL; pilot pending |
| G6 | Reproduce #645 on 0.31.1 or document fix with test | BLOCKED |
| G7 | Local hook fail-closed mandatory behavior | BLOCKED; current design abstains on incomplete |
| G8 | GitHub Action required-review behavior with real reviewer | BLOCKED; no HSO reviewer run |
| G9 | Reproducible AI-review benchmark on 0.31.1 | BLOCKED |
| G10 | HSO EAA adapter + CP-07 independent acceptance | BLOCKED |

**Disposition: CANDIDATE / PARTIAL / NOT_INTEGRATED.** There is no VERIFIED or HOST_VERIFIED claim. The next permitted transition is evidence completion and independent technical acceptance, not runtime enablement by inference.
