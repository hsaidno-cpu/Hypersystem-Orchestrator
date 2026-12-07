# Open Vetta Adapter and Integration Contract

**Adapter ID:** `hso-vetta`  
**Target:** Open Vetta desktop / CLI host  
**Document version:** 0.1.0  
**Status:** ADAPTER_IMPLEMENTED (skills-only package) — host activation and runtime NOT_RUN  
**Assessment date:** 7 December 2026

## 1. Purpose and classification

This contract defines how HSMART–HSO may use Open Vetta as an external development workbench without transferring ecosystem authority to the host.

Open Vetta is a local-first, extensible desktop AI agent. Its upstream repository includes a desktop app, CLI host, MCP/runtime packages, skills, plugin and theme SDKs, remote-development support, GitHub Workbench, batch tasks, local automation and a design canvas.

**Classification:** external development host / platform adapter target.

It is not:
- an HSMART Control Plane or canonical capability registry;
- an HSO parent repository or child-plugin source of truth;
- an HACP policy decision point, approval authority or action ledger;
- a persistent cloud execution runtime or replacement for Kestra/Temporal;
- proof that a capability has passed HSMART evaluation or HSO host acceptance.

Vetta is an independently maintained upstream project. HSO will own only its adapter contract, host-specific package and acceptance evidence. No upstream source is copied, forked, patched or silently vendored by this proposal.

## 2. Exact source and license baseline

| Attribute | Observed value |
|---|---|
| Upstream repository | [openvetta/open-vetta](https://github.com/openvetta/open-vetta) |
| Assessment release | [v0.6.42](https://github.com/openvetta/open-vetta/releases/tag/v0.6.42) |
| Assessment commit | `1b5b313b8b875d2f5c853170cb2fcdd8b99c8c3f` |
| Release publication | 7 December 2026 |
| Desktop package version | 0.6.42 |
| CLI package | `@vetta/cli-host` (workspace package version 0.0.1 in the inspected source) |
| Repository language | TypeScript; repository also contains Swift, Kotlin and Go components |
| Repository license | Apache-2.0 |
| Third-party notices | `NOTICE` contains separate component licenses, including MIT, Apache-2.0 and LGPL-2.0-or-later components |
| Commit verification | GitHub reports the pinned commit as unsigned |
| Host test | NOT_RUN |
| Runtime test | NOT_RUN |

The version and SHA above are an assessment pin, not a blanket authorization to install or redistribute. Re-check the tag-to-commit mapping, release asset digests, build inputs, generated binaries and dependency licenses before creating a distributable adapter. Preserve upstream LICENSE and NOTICE obligations. Do not infer that every bundled asset or dependency is Apache-2.0.

## 3. Proposed topology

```text
                         GOV-01
                           |
                           v
              HSMART governance / policy contracts
                           |
                           v
                 HACP Action Envelope + Ledger
                           |
                           v
               HSO host-adapter / capability map
                           |
                           v
                 Open Vetta (operator host)
                  |        |          |
                Skills    MCP      Agent RPC
                  |        |          |
                  |        v          |
                  |   HSMART D06      |
                  |   Gateway         |
                  |        |          |
                  |   D08 Identity    |
                  |   + Policy        |
                  |        |          |
                  |   D02 Registry    |
                  |   / D09 Evidence  |
                  |                   |
                  +---- operator -----+
                       review / PR
                           |
                           v
                  GitHub source + CI
```

The diagram describes the intended boundary, not deployed connectivity. HSMART's current repository describes a KM 1 application foundation, not a production platform; KM 0 / KM 1 exit gates remain open and no production gateway or runtime is claimed. Until the D06 gateway and D08 authorization path exist, Vetta must not be configured as a live HSMART MCP client.

## 4. Responsibility and extension mapping

| Vetta surface | Intended HSMART–HSO use | Initial decision |
|---|---|---|
| Skills / `SKILL.md` | Present reviewed HSO procedures, design standards and contributor workflows to the operator | First packaging candidate; instructions are not permissions |
| MCP connectors | Discover/query authorized HSMART capabilities through D06, with D08 authorization and audit | Future read-only path; endpoint not available yet |
| Plugin SDK / `plugin.json` | Optional HSO-specific pages, panels and workflow presentation | GATED; renderer code is not an arbitrary-code sandbox |
| `vetta-agent-rpc` / CLI | Possible supervised local agent subprocess for a bounded engineering task | EXPERIMENTAL; protocol and policy binding not validated |
| GitHub Workbench | Triage issues, inspect PRs/checks and draft proposed changes | Optional operator UI; requires local GitHub CLI authentication |
| Batch tasks / automation | Repeat a proven, bounded task across local project directories | Local convenience only; not durable HACP scheduling |
| Remote development | Supervised work on a remote clone | Elevated risk: no remote sandbox; SSH user's permissions apply |
| Vetta Design | Prototype Mission Control, Observatory and adapter UI | Visual artifact only; source and evidence still go through Git review |

### 4.1 Why skills come first

A skill can expose a repeatable method without granting the host new execution authority. HSO should first package a small, reviewed set of procedures such as:
- HSMART/HSO repository reconnaissance and source-authority checks;
- PRD-to-bounded-work-package decomposition;
- evidence manifest preparation and exact-head verification;
- adapter conformance planning;
- documentation and design artifact review.

The skill package must preserve canonical source references, ownership, version, license/provenance, required inputs, expected outputs, risk notes and status. It must not embed secrets, private instruction snapshots that are not licensed for distribution, or claims that unimplemented HSO endpoints are available.

### 4.2 MCP is conditional on HSMART

The target interaction is Vetta → authenticated MCP client → HSMART D06 Distribution Gateway → D08 Access & Identity → Registry / Evaluation / permitted read APIs.

The gateway must enforce authorization server-side for every call. Host UI consent, skill instructions or an agent-generated plan cannot substitute for principal identity, policy evaluation, scopes, entitlements, revocation and audit. A client-provided identity or approval statement is untrusted input.

For the first live proof, expose read-only operations only, such as capability discovery, source metadata retrieval and verification receipt lookup. Mutating capability publication, synchronization, GitHub writes or runtime execution are out of scope until separate action contracts and negative tests exist.

### 4.3 Agent RPC is not yet a production execution contract

The inspected `apps/cli-host/README.md` identifies `vetta-agent-rpc` as a dedicated JSONL RPC sidecar. That proves an executable entrypoint exists in the source tree; it does not prove a stable public protocol or suitability as an HACP worker.

Before any HSO subprocess adapter is implemented, validate:
- protocol and schema version negotiation;
- request identity, correlation IDs and idempotency;
- exact project/workspace root and allowed filesystem scope;
- tool allowlists and denial behavior;
- cancellation, timeout and child-process termination;
- concurrent session isolation and resource cleanup;
- event ordering, stdout protocol purity and stderr diagnostics;
- crash recovery and receipt completeness;
- binding to HACP Action ID, target SHA, scope digest, expiry and nonce.

Until those tests pass, RPC invocation remains disabled for governance-sensitive work.

## 5. Security, trust and authority boundaries

### 5.1 No authority inheritance

A Vetta permission prompt means the user allowed a host operation. It does not mean HSMART policy allowed the operation, an HACP action was authorized, or GOV-01 approved a repository mutation.

All governance-sensitive operations remain bound to an HACP Action Envelope containing at minimum:
- unique Action ID and one target repository/operation;
- exact base SHA and expected head SHA;
- canonical scope and scope digest;
- required CI/evaluation evidence;
- expiry and one-time nonce;
- GOV-01 approval or an already ratified bounded policy grant;
- final receipt with before/after digests and actual result.

Any SHA, scope, CI or target change invalidates the approval and requires re-evaluation. No Vetta prompt, plugin permission, CLI argument or MCP payload may mint a permit.

### 5.2 Explicitly restricted actions

Unless a separate exact-scope HACP permit authorizes a bounded action, the Vetta host must not:
- merge a PR, deploy or publish a release;
- alter branch protection, repository rulesets, environments or secrets;
- provision or reveal credentials, tokens, cookies or private keys;
- change HSMART/HACP policy, grants, entitlements or autonomy level;
- write directly to canonical capability records or evidence ledgers;
- activate an unverified plugin, skill, MCP server or child capability;
- perform destructive or out-of-scope remote-host operations.

The preferred development path is an isolated branch, auditable diff, CI, review and draft PR. Merge and production operations remain separate human-controlled actions.

### 5.3 Host-specific risks

- **Remote development:** upstream README says remote projects have no sandbox and commands use the SSH login account's permissions. Do not use this mode for privileged or production changes.
- **Plugin runtime:** upstream README says plugins run in the desktop renderer and are curated code, not an arbitrary-code sandbox. Keep privileged credentials outside plugins; review every requested capability and host permission.
- **Local automation:** runs on the user's computer and requires Vetta/the computer to remain active. Do not treat it as a persistent control-plane worker.
- **GitHub Workbench:** requires GitHub CLI authentication. Use a dedicated least-privilege identity. Its confirmation UI is not the GOV-01 approval system.
- **Model/provider traffic:** local-first does not mean zero network traffic. Provider, plugin, MCP, webhook, IM and update traffic each need their own data-boundary review.

## 6. Integration phases and exit criteria

| Phase | Scope | Exit evidence | State |
|---|---|---|---|
| V0 — Source and rights baseline | Pin release/commit; inspect LICENSE, NOTICE, dependency graph, build modes and release assets | Exact source manifest, lockfile-derived CycloneDX BOM, license review and provenance record | PARTIAL: source pin/tag mapping and lockfile BOM recorded; unsigned commit, non-immutable release, asset re-hash and complete license scan remain open |
| V1 — Adapter contract | HSO platform registry and this host-specific contract | Registry validation; responsibility, threat and feature-gap review | IMPLEMENTED in PR #103 |
| V2 — Skills package | Build a minimal HSO-authored skills-only package | Package digest, manifest, static validator, no secret/private-source leakage | ADAPTER_IMPLEMENTED in this PR; 3 skills, manifest/frontmatter validator and tests |
| V3 — Host activation | Install into named Vetta build on a disposable profile; discover and invoke skills | Versioned host receipt, invocation transcript, lifecycle and rollback | NOT_RUN — requires a live Vetta Desktop session |
| V4 — Read-only MCP | Only after HSMART D06/D08 test endpoint exists | Authenticated discovery/read calls, scope denial, revocation and audit receipts | BLOCKED: endpoint not available |
| V5 — Controlled RPC proof | Local disposable repository and isolated test data only | Versioned protocol contract, negative tests, cancellation, Action-envelope binding and complete receipts | BLOCKED: protocol/host acceptance pending |
| V6 — Lifecycle and security | Update, disable, uninstall, rollback, process isolation and redaction | Independent security review and reproducible test evidence | NOT_RUN |

The lifecycle is evidence-driven: this adapter is now `adapter_implemented` because the three-skill source package, schema-v3 manifest, static validator, regression tests and activation contract exist on the reviewed PR branch. It must remain host activation `NOT_RUN` until a named Vetta Desktop build discovers, installs and invokes the skills on a disposable profile. It may become `host_tested` only after that host receipt and the non-mutation, reserved-action and lifecycle tests pass. `runtime_verified` remains a separate, later gate requiring authenticated end-to-end integration and negative security tests.

## 7. Initial work packages

1. **VETTA-WP-01 — Upstream source assurance:** PARTIAL. Exact source/tag and lockfile-derived CycloneDX BOM are recorded; unsigned commit, mutable release, missing independent asset re-hash and incomplete license inventory remain open.
2. **VETTA-WP-02 — HSO skills adapter:** IMPLEMENTED on the HSO PR branch. Three HSO-authored skills, schema-v3 source manifest, validator, regression tests and update/rollback/activation guidance are present.
3. **VETTA-WP-03 — Host acceptance:** PREPARED / BLOCKED. Preview branch, host test plan and receipt template exist, but no verified Vetta binary has been installed and no named desktop host is available to this repository-side run. Host tests remain NOT_RUN.
4. **VETTA-WP-04 — HSMART read-only gateway conformance:** wait for a real D06 test endpoint and D08 principal/scopes; exercise authorized reads and denied writes.
5. **VETTA-WP-05 — RPC feasibility spike:** inspect the versioned JSONL protocol and run isolated negative tests; do not connect to production repositories or credentials.

WP-04 and WP-05 do not block the skills-only documentation/package track, but they remain separate gates and cannot be claimed complete by static CI.

## 8. Current evidence and limitations

Observed source and implementation facts:
- Vetta repository: `openvetta/open-vetta`, public, Apache-2.0 at repository level, with separate NOTICE obligations.
- Release: `v0.6.42`, published 7 December 2026; tag target and commit `1b5b313b8b875d2f5c853170cb2fcdd8b99c8c3f`.
- GitHub reports the pinned commit unsigned and the release `immutable=false`.
- GitHub lists publisher-declared SHA-256 digests for 25 release assets; no asset bytes were downloaded and independently re-hashed.
- The Bun lockfile records 62 workspaces, 3,319 packages, 3,257 SHA-512 integrity values, 3,155 tarball URLs, and 3,154 URLs from `registry.npmmirror.com`.
- The `package.json` root name (`open-vetta`) differs from the Bun lock root name (`pi-monorepo`); 60 peer dependency references are unresolved in the lock graph.
- A CycloneDX 1.6 lockfile-derived source BOM and third-party NOTICE inventory are preserved under `docs/evidence/vetta-v0.6.42/`; this is not a binary SBOM or a complete license report.
- HSO has three HSO-authored Skills (`hso-ecosystem-audit`, `hso-bounded-engineering`, `hso-evidence-assurance`) and a schema-v3 source manifest on the proposed PR branch. Exact-head static validation and the repository's 266-test suite passed.
- The preview marketplace branch is `vetta-preview-20261207`, containing only the three Skill entries and a preview index.

Not established:
- no Vetta binary has been installed based on this partial provenance evidence;
- no Vetta Desktop host was activated, no marketplace source was added to a live host, and no skill was invoked;
- no live authorization-denial, disable/uninstall, rollback or isolation test was run;
- no HSMART MCP gateway endpoint was connected and no Agent RPC session was tested;
- no HSMART/HACP production deployment or runtime is implied.

**Current disposition: ADAPTER_IMPLEMENTED / SOURCE_ASSURANCE_PARTIAL / HOST_ACTIVATION_NOT_RUN.** The three-skill package is ready for a controlled host acceptance test only after the Vetta binary source/provenance gate is independently closed. This proposal does not authorize installation of unverified binaries, credential provisioning, repository mutation, merge, deployment or autonomy expansion.


## WP-01 and WP-02 implementation receipts

- WP-01 source report: [SOURCE-ASSURANCE.md](evidence/vetta-v0.6.42/SOURCE-ASSURANCE.md)
- WP-01 machine-readable report: [source-assurance.json](evidence/vetta-v0.6.42/source-assurance.json)
- WP-01 lockfile-derived SBOM: [bom.cdx.json](evidence/vetta-v0.6.42/bom.cdx.json)
- WP-02 Vetta source manifest: .vetta/marketplace.source.json
- WP-02 HSO skills: hso-ecosystem-audit, hso-bounded-engineering, hso-evidence-assurance
- WP-02 static validator: tools/validate_vetta_adapter.py

The source BOM is CycloneDX 1.6 and lockfile-derived (62 workspaces, 3,319 locked packages). It is not a binary SBOM. WP-01 remains PARTIAL until binary hashes, trusted provenance and a complete license report are available.

See the Vetta host activation guide. The preview distribution lives on branch vetta-preview-20261207; it is not published to gh-pages.
