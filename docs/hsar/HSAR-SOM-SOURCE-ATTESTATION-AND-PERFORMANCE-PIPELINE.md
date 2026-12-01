# HSAR-SOM Canonical Source Attestation & Performance Evidence Pipeline

**Status:** additive implementation in PR #78; source collection is read-only; evidence production is not a live host invocation.

## 1. Evidence classes and strict boundaries

| Evidence | What it proves | What it does not prove |
|---|---|---|
| `source_snapshot` | Canonical GitHub repository identity, visibility, remote node ID, exact commit/tree, package version, manifest path/blob SHA, and complete-tree digest | That any skill behaves correctly |
| `package_integrity_test` | Independent structural checks against the exact source tree, including manifest, README and skill entrypoint blob integrity | LLM quality, task success, host invocation or end-user outcomes |
| `unit_test` | A real, parseable upstream GitHub Actions test summary from the exact pinned commit and GitHub Actions app | That a skill produces correct results in ChatGPT, Codex, Claude or another host |
| `integration_test` / `host_invocation` / `benchmark` | Reserved for later real receipts with named host/runtime, exact model/version, test oracle, input dataset and observable output | Anything not actually executed and recorded |

The pipeline emits performance evidence only for the dedicated meta-capability `source.package_integrity`. It does **not** promote functional claims such as analysis, code generation, geospatial reasoning or orchestration merely because a package has green structural CI.

## 2. Canonical source manifest

`catalog/hsar-som-source-attestation-manifest.json` lists seven child repositories for which exact source pins and identity evidence existed in the HSO catalog. It deliberately excludes:
- HSMART, which is a separate platform repository.
- Candidate repositories with incomplete source trees.
- Plugin identities whose canonical Git source was not identified.
- Redirect-only aliases.

The manifest pins exact commits and expected package versions. Video Explainer source is attested as 4.1.9, not as the 4.1.12 Plugin Creator deployment; source/deployment mismatch remains visible.

## 3. Source collector

Run locally in a trusted environment:

```bash
python tools/validate_hsar_som_source_manifest.py
python tools/hsar_som_source_attestation_collector.py \
  --output ./hsar-som-source-receipt.json --allow-partial
```

Collector operations are GET-only:
1. Read remote repo metadata and compare canonical `full_name`, GitHub `node_id`, visibility and active state.
2. Read the exact pinned commit and commit tree.
3. Reject truncated Git trees.
4. Verify package manifest path, blob SHA and declared version at the exact commit.
5. Verify README and declared skill roots.
6. Compute the complete package-tree digest using `HSAR-GIT-TREE-SHA256-V1`.
7. Sign the source evidence record with the source-only signing key.

Any mismatch becomes `UNVERIFIED`; there is no fallback to default branch, a similar-name repo, a latest tag or a package display name.

## 4. Independent evaluation

Run only after a signed source receipt exists:

```bash
python tools/hsar_som_ci_performance_attestor.py \
  --source-receipt ./hsar-som-source-receipt.json \
  --output ./hsar-som-performance-receipt.json --allow-partial
```

The evaluator:
- Re-fetches remote repository identity and the exact commit/tree.
- Recomputes the full-tree digest.
- Re-fetches and verifies manifest, README and each SKILL.md blob by Git blob SHA.
- Reads GitHub Actions check-runs for the exact source commit, only from the GitHub Actions app.
- Downloads the job log and parses an explicit unittest, pytest or supported Node test summary.
- Does not invent a sample count if logs lack a parseable test summary.
- Attests failed or inconclusive test outcomes as such; a failed exact-SHA test is not discarded.
- Uses separate role-scoped signing keys and evaluator IDs for package-integrity and upstream CI evidence.

Test skips are excluded from the statistical sample denominator. A skipped test cannot be counted as a pass.

The initial 2-run / 2-evaluator / 2-key / 10-sample / Wilson-lower-bound policy is a conservative gate for this package-integrity meta-capability. It is not calibrated for functional plugin capabilities and is not evidence of external-host performance. HMAC keys are distinct by role and secret, but separate key IDs alone do not prove organizational separation of duties; production custody still needs a documented independent control model.

## 5. Runtime secrets and read-only access

The trusted runtime must supply:
- `HSAR_SOURCE_GITHUB_TOKEN`: required fine-grained token with read-only Contents and Actions access to all seven pinned repositories, including the private Anatomi Prompt, Vibe Coding Mentor and PRE source repos. The workflow fails before collection if this token is missing; the HSO repository's default `GITHUB_TOKEN` is not treated as cross-repository private-source access.
- `HSAR_EVIDENCE_HMAC_KEYS_JSON`: role-scoped keys with unique high-entropy secrets:
  - `hsar-source-collector` -> `source_snapshot` only.
  - `hsar-static-package-evaluator` -> `package_integrity_test` only.
  - `hsar-upstream-ci-evaluator` -> `unit_test` only.
  - Existing decision-receipt signer remains scoped only to `decision_receipt`.

Never put real secrets in the source repository, manifest, artifacts or logs. The manual GitHub Actions job is restricted to an explicit workflow-dispatch request on `main` by `hsaidno-cpu`, with a separate boolean gate and protected environment. PR validation does not read signing secrets.

## 6. Actual CI observations at the pinned source commits

Previously observed exact-commit jobs included:
- SKILL ANALYZER portability suite: 74 tests passed; a separate build/deploy check failed and Terraform check did not report test counts.
- A.S.F.R.E.E static-validation suite: 110 tests passed.
- Video Explainer static-validation suite: 138 tests passed.
- Vibe Coding Mentor package-contract suite: 4 tests passed.
- Anatomi Prompt pinned checks included a failed Node 18 build and cancelled Node 20/22 builds.
- Skill Developer Orchestrator and PRE pins had no check-runs available at the recorded pins.

These historical observations are input context for the collector, not pre-issued HMAC evidence. The evaluator will fetch and re-check exact commit checks when the signed pipeline is run. If a source repo is private and the token cannot access it, its state remains `UNVERIFIED`.

## 7. Remaining evidence gates

1. Run the collector with production read-only source access and trusted source signer custody.
2. Run the evaluator from the same immutable source receipt and verify all resulting signatures.
3. Populate the HSAR capability graph only with the signed receipts and exact source bindings.
4. Build real functional evaluation suites with objective oracles for each capability; do not map package-integrity status onto unrelated skills.
5. Calibrate candidate ranking against historical task outcomes and independent evaluator results.
6. Prove remote WORM retention and read-back for decision receipts.
7. Perform separately authorized live host acceptance.

The collector and evaluator do not change repositories, invoke plugins, modify HSO routing, merge, deploy, grant permissions or increase autonomy.
