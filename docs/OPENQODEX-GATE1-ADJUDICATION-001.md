# HSO-EAA-GATE1-ADJUDICATION-001

**Record ID:** HSO-EAA-GATE1-ADJUDICATION-001  
**Version:** 1.0.0  
**Date:** 24 December 2026  
**Evaluation:** HSO-EAA-CANDIDATE-OPENQODEX-001  
**Component:** openqodex-external-engineering-assurance-engine  
**Gate:** 1 — scanner candidate adjudication  
**Disposition:** PASS — all five scanner candidate records have an evidence-backed verdict  
**Component lifecycle:** PROPOSED / PARTIAL / NOT_CONNECTED

## 1. Exact-scope replay provenance

The original PR #121 scan did not persist raw candidate evidence. This replay restores that evidence using the exact original comparison:

| Field | Value |
| --- | --- |
| Target repository | hsaidno-cpu/Hypersystem-Orchestrator |
| Original PR | [#121](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/121) |
| Base SHA | `bfcc6a29187246c9c6a191bed9f983533f202c81` |
| Head SHA | `c0c14cd0f5714fe4b207151a84d561c2d4ce515d` |
| Target tree SHA | `84c56dcecaec65facf4b99bf285d9cb9ed0d8e79` |
| Diff SHA-256 | `a0fb31b3a9ec7d793ae87e7aa45c3117226f5a3601455611af5083c5a564aaa8` |
| Changed-path scope SHA-256 | `25a518faafc2d9d3c54724215295c5cfa4b84a09bf6f540a13823cfc8f408584` |
| Target workflow | `.github/workflows/openqodex-candidate-pilot.yml` |
| Git blob SHA of target workflow at original head | `5f2a6ceaa8ab37359678bddc1fd870f6d53b5241` |
| OpenQodex package | `0.31.1` |
| OpenQodex source commit | `60e05b23d08b56926b1a5711b94f6bcc56840f75` |
| Replay PR | [#124](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/124) (DRAFT, unmerged) |
| Replay workflow run | [51488163872](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/51488163872) |
| Replay job | `159117034310` |
| Replay run head | `116dd2f55c15377b00e4e6afd07e07bb50da4d78` |

The replay invokes scanner-only mode with AI review disabled. No model credential is used. The scan exit code is 0; `scan.json` contains five candidate records, five `kept` trail entries and `trailOmitted=0`.

## 2. Immutable artifact and integrity verification

Artifact:

- Name: `openqodex-eaa-pr121-replay-c0c14cd0f5714fe4b207151a84d561c2d4ce515d`
- Artifact ID: `17727689659`
- GitHub artifact digest: `sha256:e4344247d75f7f7b6cf0e4c29debea0d4222cea2cb2e672e7bcdb1deec7580c8`
- Size: 11,351 bytes
- Manifest SHA-256: `aa4dd40ef1ae281e28d7e3b82c4118422fca04115eba4ecef366416c82d8f017`
- `scanner/scan.json` SHA-256: `8c67abe3abccba353a502aa8e87cecb6037127c5e6c9ff6a9804eee978ac3e77`
- `scanner/report.json` SHA-256: `c3525a6f901bbe1cad3378133cd681beba5db9b8831e5cf9d825e9705dd8a94e`
- `scanner/report.sarif` SHA-256: `4101698cbb77bff1d80c57529c1f89b6fb1304c4572516f3f5671bd0f0b075f6`

All eight artifact files were independently hashed and size-checked against the manifest: **8/8 PASS, zero mismatches**. The replay target worktree is stored outside the upload directory; the final artifact contains scanner evidence and provenance only, not a copy of the HSO source tree.

The npm package provenance records the registry tarball and integrity:
`sha512-QiWOhXNYBvnBk9FKR3CXLQDXR+x+q2c8zXD6yIVyUYzRyZ9BOOMSVbIaWD4ht/oJ57HiszraiR0w0d+QMH0Yyw==`.

## 3. Candidate-by-candidate adjudication

The source file at the exact target head contains `actions/checkout@v4` at line 24 and `actions/setup-node@v4` at line 29. The workflow did not set `persist-credentials: false` on checkout. The exact source blob is identified in Section 1.

| Candidate | Scanner / rule | Location | Scanner severity | Verdict | Adjudication |
| --- | --- | --- | --- | --- | --- |
| c1 | Zizmor / `unpinned-uses` | workflow:24 — `actions/checkout@v4` | High / major | CONFIRMED | Tag reference is not a full commit-SHA pin. It is mutable under GitHub's reference model and violates the configured blanket hash-pin policy. Unique finding U1. |
| c2 | Zizmor / `unpinned-uses` | workflow:29 — `actions/setup-node@v4` | High / major | CONFIRMED | Tag reference is not a full commit-SHA pin. It is mutable under GitHub's reference model and violates the configured blanket hash-pin policy. Unique finding U2. |
| c3 | Semgrep / `github-actions-mutable-action-tag` | workflow:24 — same checkout reference as c1 | Medium / minor | CONFIRMED_DUPLICATE_OF_C1 | Independent scanner corroboration of U1 at the same path and line. Keep the source record; do not count it as a fourth unique defect. |
| c4 | Semgrep / `github-actions-mutable-action-tag` | workflow:29 — same setup-node reference as c2 | Medium / minor | CONFIRMED_DUPLICATE_OF_C2 | Independent scanner corroboration of U2 at the same path and line. Keep the source record; do not count it as a fourth unique defect. |
| c5 | Zizmor / `artipacked` | workflow:23–26 — checkout configuration | Low / nitpick | CONFIRMED_LOW_RISK_CONFIG_WEAKNESS | The workflow omitted `persist-credentials: false`. For checkout v4, the token is persisted in the repository's local `.git/config` by default. This is a real credential-persistence exposure surface, not evidence that the token was actually exfiltrated. Unique finding U3. |

### U1 — mutable checkout action reference

The original workflow uses `actions/checkout@v4`. A tag or branch reference is symbolic; the upstream owner can move it to another commit without changing the workflow text. Zizmor's `unpinned-uses` documentation describes this exact risk and its default blanket hash-pinning policy.

**Verdict:** CONFIRMED.  
**Recommended remediation:** Replace `@v4` with an approved full 40-character commit SHA and retain the human-readable version comment. Do not use a guessed SHA.

### U2 — mutable setup-node action reference

The original workflow uses `actions/setup-node@v4`, also a symbolic tag instead of an immutable commit pin.

**Verdict:** CONFIRMED.  
**Recommended remediation:** Replace `@v4` with an approved full 40-character commit SHA and retain the human-readable version comment. Do not use a guessed SHA.

### U3 — checkout credential persistence

The original checkout step did not specify `persist-credentials: false`. Official checkout v4 documentation states that the auth token is persisted in local Git configuration and that the input opts out of this behavior. Zizmor describes the resulting local credential-persistence and possible artifact-exposure surface.

The workflow grants `contents: read`; this limits the token's permission scope but does not remove the credential from the checkout configuration. No evidence in this replay establishes that the token was read, copied or exfiltrated. The finding is therefore confirmed as a configuration weakness, **not** classified as a confirmed credential breach.

**Verdict:** CONFIRMED_LOW_RISK_CONFIG_WEAKNESS.  
**Recommended remediation:** Add `persist-credentials: false` unless a later step demonstrably requires authenticated Git operations. The reviewed workflow does not declare a subsequent push or authenticated remote-write operation.

## 4. Scanner output interpretation

- Five scanners ran; seventeen had no matching files for this change.
- Semgrep 1.94.0 retained two candidates.
- Zizmor 1.30.1 retained three candidates.
- Gitleaks 8.21.2, OSV-Scanner 2.6.0 and Actionlint 1.7.7 ran and retained zero candidates.
- The report contains four findings above its reporting threshold (two major and two minor). c5 remains present in `scan.json` and was adjudicated despite being below the report threshold.
- No scanner candidate is labelled FALSE_POSITIVE.
- The two Semgrep records are retained as corroborating duplicate evidence, not silently discarded.

**Unique underlying issues:** 3 (2 high/major action-pin issues, 1 low credential-persistence weakness).  
**Candidate records adjudicated:** 5/5.  
**Unadjudicated candidates:** 0.  
**Confirmed credential exfiltration:** none established.

## 5. Decision and limits

**Gate 1: PASS.** Its stated acceptance condition is satisfied: each of the five candidate records has an explicit verdict, source location, evidence identity and technical rationale.

This verdict is limited to adjudication of the five scanner candidates from the exact original PR #121 diff. It does not establish:

- that OpenQodex's AI-review stage is reliable or that issue #645 is fixed;
- that GitHub Action `review: required` fails closed for timeout, unavailable or incomplete review;
- reproducibility of the 0.31.1 AI-review benchmark;
- complete recursive license/SBOM closure;
- HSO-EAA Adapter integration or Action Ledger binding;
- independent CP-07 acceptance;
- capability `VERIFIED` or `HOST_VERIFIED` status.

Gate 2 may now be prepared, but remains a separate acceptance gate. No runtime connection, adapter implementation, merge/deploy authority, capability promotion or GOV-01 approval is inferred by this record.

## 6. References

- [Original HSO PR #121](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/121)
- [Exact target workflow at original head](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/blob/c0c14cd0f5714fe4b207151a84d561c2d4ce515d/.github/workflows/openqodex-candidate-pilot.yml)
- [Exact replay workflow run](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/51488163872)
- [Zizmor `unpinned-uses` and `artipacked` rules](https://docs.zizmor.sh/audits/)
- [GitHub checkout v4 credential behavior and remediation](https://github.com/actions/checkout/blob/main/README.md?plain=1)


## 7. Repeat exact-scope replay on latest PR #124 head (24 December 2026)

The exact PR #121 comparison was run again after the replay workflow was corrected to keep the detached target worktree outside the evidence upload directory. The second run reproduces the same five candidate records:

- Workflow: [51488993586](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/actions/runs/51488993586), job `159119826402`, conclusion SUCCESS.
- Replay workflow head: `d8e71956039b6a957f50fa0a8c793266a6c93aa9`.
- Exact target base/head/tree/diff/scope digests: identical to Section 1.
- Artifact: [17729130469](https://api.github.com/repos/hsaidno-cpu/Hypersystem-Orchestrator/actions/artifacts/17729130469), name `openqodex-eaa-pr121-replay-c0c14cd0f5714fe4b207151a84d561c2d4ce515d`, 11,390 bytes, GitHub artifact digest `sha256:0eb77fcdd1203d54bd94cb42181e4272c29805b887f9ac59344c558240b8360a`.
- Second run manifest confirms candidate count 5, scan exit code 0, five kept trail entries, no omitted trail entries.
- All eight files were independently hashed and size-checked against this run's manifest: 8/8 PASS, zero mismatches.
- Candidate identities, scanner rules, file locations and severities match the first clean replay. Unique underlying issue count remains three; c3/c4 remain corroborating duplicates, not false positives.

The repeat reduces the risk that Gate 1's candidate list is an artifact of a one-off scan, but it is not a benchmark reproducibility claim and does not generalize beyond this exact diff.
