# Feynman Source Assurance Report

**Report ID:** FEYNMAN-WP-01-SA-001  
**Version:** 0.1.0  
**Assessment date:** 2026-12-08  
**Method:** Read-only GitHub source, release and workflow review  
**Upstream:** Companion-Inc/feynman  
**Pinned source:** 334e3265291e200bff927f5408c9a44370b9b9ef  
**Release:** v0.5.80 / @companion-ai/feynman 0.5.80  
**Overall:** PARTIAL — NOT CLEARED FOR INSTALLATION OR HOST ACTIVATION

## 1. Executive result

The reviewed upstream is identifiable and has useful software supply-chain evidence. GitHub reports a valid commit signature; release v0.5.80 targets the same immutable source SHA; the upstream publisher workflow completed successfully. Its logs show npm package provenance resolving to that source commit and consumer installation checks succeeding across multiple operating systems and Node versions.

This is stronger than a README-only review, but it is not sufficient to mark the dependency secure or WP-01 complete. Upstream explicitly allowlists a known minimatch advisory; an independent SBOM, full transitive license review, independent HSO vulnerability scan and fresh HSO installation/reproduction have not been performed. MCP and telemetry controls also require isolated host validation.

**Decision:** preserve v0.5.80 as a documentation pin baseline. Do not install it into a persistent HSO runtime, expose it to HSO tools, promote the HSAR candidate or activate a host route yet.

## 2. Assessment scope and limitations

Read-only inspection covered:
- GitHub repository metadata, main branch, release metadata and release assets;
- README, AGENTS.md, CONTRIBUTING.md, LICENSE, package.json, package-lock.json, .nvmrc and .env.example;
- Unix and Windows standalone installer scripts;
- Node version guard, Pi launcher/runtime, telemetry implementation and configuration guide;
- npm vulnerability audit helper, npm provenance verifier and publisher workflow;
- upstream GitHub Actions run, job summaries and selected log evidence;
- HSO plugin descriptor, package schema, source-onboarding procedure, HSAR operating contract, execution policy and current parent revision.

Not performed:
- no local clone of Feynman;
- no local npm install or npm audit;
- no SBOM generation;
- no independent local source or binary scan;
- no installer execution;
- no execution of Feynman's test suite;
- no downloaded release bundle independently re-hashed;
- no live MCP server attached;
- no HSO adapter or host invocation.

This is a documentation- and source-inspection-backed preliminary assurance report, not a full source-level security audit.

## 3. Source identity and exact pin

| Field | Observed value | Assessment |
|---|---|---|
| Repository | https://github.com/Companion-Inc/feynman | IDENTIFIED |
| Default branch | main | OBSERVED |
| Main head | 334e3265291e200bff927f5408c9a44370b9b9ef | PINNED |
| Latest release observed | v0.5.80 | OBSERVED |
| Release target commit | 334e3265291e200bff927f5408c9a44370b9b9ef | MATCH |
| Package | @companion-ai/feynman@0.5.80 | OBSERVED |
| Lockfile | lockfileVersion 3 | OBSERVED |
| Package-lock Git blob SHA | 571e492767583a9c4a0130fbe811b9dd9544097e | RECORDED |
| Git commit signature | GitHub verified=true, reason=valid | PROVIDER PASS |
| Release publisher run | 47662164750 | SUCCESS |

The release and source revision are aligned. GitHub reports the source commit signature valid. This establishes source identity and signature evidence, not that every distributed runtime artifact is benign.

### 3.1 GitHub-reported release asset digests

These SHA-256 values were returned by GitHub release metadata. They were not independently recomputed by this assessment.

| Release asset | Size (bytes) | GitHub-reported SHA-256 |
|---|---:|---|
| feynman-0.5.80-darwin-arm64.tar.gz | 126686411 | 6db64b0d127c6d6030f4922d75a1242109b4eb9879a1cbe883a6d42bd10d28b3 |
| feynman-0.5.80-darwin-x64.tar.gz | 128313008 | 9e92110b0214e142b1288ab9851917af12fad3cdf5730b58fd1194d23b4050c5 |
| feynman-0.5.80-linux-arm64.tar.gz | 133518640 | 25ae762de6b793c5c69c7bbaa395ecf769c16e189862582b12bf73bd671bf2c1 |
| feynman-0.5.80-linux-x64.tar.gz | 149858907 | 126cac327918512a9083e784fa31ffd6f88040a0463c5595faba17cdc3f34e42 |
| feynman-0.5.80-win32-x64.zip | 132007699 | 6e5b98a90760dbbdc0c1f4154b31b33749b8e82c6092b2ee2d744764a4ce26ed |
| SHA256SUMS | 493 | 3e5b40e6d68853bbd2327ec55a6fc7e0d71fe6e1430a6d34c4bd825098466931 |

The npm integrity visible in the upstream publisher verification log is:

sha512-AXQ+nNRzKbviyHP+EWiZtvXmdDrlgAYBSZxTePadwOzdbAKLkzLuG5ihe+CSAE991ZEGmWMhXpCY4fBtEFhqFQ==

## 4. Source-to-artifact provenance and upstream CI

GitHub Actions run 47662164750 (Publish and Release) completed with SUCCESS on 2026-12-06 and used the pinned source commit.

Observed successful jobs include:
- version-check;
- source/package verification;
- package consumer checks on Ubuntu, Windows and macOS using Node 22.22.0, 24.21.0 and 26;
- native bundle builds for darwin-arm64, darwin-x64, linux-arm64, linux-x64 and win32-x64;
- npm publish;
- GitHub release creation;
- published-state verification.

The published-state verification logs show:
1. npm package integrity was fetched and compared with expected integrity;
2. npm signature/attestation material was checked using npm audit signatures;
3. the upstream provenance verifier resolved the source commit to 334e3265291e200bff927f5408c9a44370b9b9ef;
4. published source SHA, release target and tag commit were compared;
5. the published consumer package was installed and the upstream npm audit helper completed.

The upstream audit helper printed "npm audit: no blocking advisories". This must be interpreted together with the explicit allowlist in Section 7. It does not mean that the dependency graph has no known vulnerabilities.

**Assessment:** strong upstream provenance and publisher evidence. Independent HSO reproduction remains NOT RUN.

## 5. License and dependency inventory

### 5.1 Direct package license

The upstream LICENSE file states MIT. package.json declares MIT for @companion-ai/feynman 0.5.80.

### 5.2 Lockfile inventory

Read-only parsing of the pinned package-lock.json found:
- 409 non-root package nodes;
- 382 distinct package names;
- lockfileVersion 3;
- all 409 nodes have license metadata;
- all 409 nodes have registry-resolved URLs and integrity values;
- zero package entries missing lockfile license metadata;
- zero package entries missing integrity metadata;
- zero non-registry resolved package references.

Observed lockfile license identifiers:

| License metadata | Package nodes |
|---|---:|
| MIT | 282 |
| Apache-2.0 | 68 |
| BSD-3-Clause | 15 |
| ISC | 20 |
| BlueOak-1.0.0 | 3 |
| BSD-2-Clause | 19 |
| Unlicense | 1 |
| 0BSD | 1 |
| **Total** | **409** |

This is a lockfile metadata inventory, not an SBOM and not a legal opinion. License fields do not replace reviewing actual license texts, notices, bundled assets, optional packages and distribution obligations.

### 5.3 Dependency install lifecycle scripts

Three package nodes are marked with install lifecycle scripts:
- esbuild 0.28.2;
- fsevents 2.3.3;
- protobufjs 7.6.6.

Their exact installation paths, platform conditions and script behaviors still need focused inspection in an isolated audit environment.

**Assessment:** direct MIT declaration PASS; transitive license/notice assessment PARTIAL; SBOM NOT GENERATED; distribution clearance NOT GRANTED.

## 6. Runtime and installation surface

### 6.1 Runtime compatibility

package.json requires Node.js >=22.22.0. The repository .nvmrc selects 24.21.0. CONTRIBUTING.md describes the supported range as 22.22.0 through 25.x, while the publish workflow tests consumers with Node 26 and the source guard only enforces a minimum of 22.22.0.

This is a runtime/documentation policy mismatch to reconcile before HSO defines its compatibility contract.

### 6.2 npm installation

The root package contains a preinstall Node-version guard. The exact published npm package was installed by the upstream consumer verification job, but HSO has not independently reproduced the installation. Dependency lifecycle scripts still require focused review.

### 6.3 Standalone installer

The README documents remote shell bootstrap commands. The Unix installer:
- resolves latest by default unless an exact version is supplied;
- downloads a release bundle and SHA256SUMS from the release URL;
- checks the archive digest;
- extracts the bundle;
- checks the bundled version and help output;
- installs the bundle and creates a command shim.

The Windows installer follows a comparable versioned bundle/checksum flow. The checksum file is downloaded from the same GitHub release location as the archive. This gives integrity checking against that checksum file, but this assessment did not independently authenticate/re-hash the checksum or archive bytes.

HSO policy must prohibit unpinned latest-channel bootstrap and remote pipe-to-shell installation. If standalone distribution is selected, use the exact release tag, capture the provider-reported digest, independently hash downloaded bytes and retain the archive and receipt.

### 6.4 Child process and environment boundary

The Pi launcher creates a child process, and the runtime environment builder spreads the parent process environment before adding Feynman-specific values. HSO must therefore construct a clean child-process environment rather than inherit the HSO environment wholesale.

Required controls:
- dedicated per-run FEYNMAN_HOME and working directory;
- explicit environment-variable allowlist;
- no HSO, GitHub, deployment, database or governance credentials;
- at most the required model-provider credential injected only into the child;
- read-only source mounts;
- bounded process lifetime, output size and file paths;
- explicit cancellation and child-process cleanup.

**Assessment:** static installer/runtime review PARTIAL; HSO installation and process-isolation tests NOT RUN.

## 7. Dependency vulnerability finding

The upstream scripts/npm-audit.mjs explicitly allowlists advisory GHSA-3924-r96c-gp9w because minimatch 11.0.9 is pinned by Pi 1.8.0.

The package lock contains minimatch 11.0.9. The reviewed GitHub Advisory/OSV entry classifies GHSA-3924-r96c-gp9w as LOW, CVSS 3.7, affecting minimatch >=11.0.6 and <=11.0.9, with 11.0.10 listed as fixed.

Upstream publisher CI allowed the exception and therefore printed "npm audit: no blocking advisories". That means no advisory outside the upstream blocking/exception policy stopped the pipeline. It is not a clean vulnerability report.

**Disposition:** OPEN LOW-SEVERITY RISK. Require one of:
1. an upstream Pi/Feynman release whose dependency graph uses a fixed version, followed by fresh audit/tests; or
2. documented HSO reachability/impact analysis, compensating isolation controls, owner recommendation and explicit GOV-01 residual-risk acceptance.

This proposal does not accept the risk on behalf of GOV-01. Independent HSO vulnerability scanning has NOT RUN.

## 8. MCP permission review

Feynman's configuration guide records external MCP servers in user-level Feynman/Pi configuration. The CLI forwards the MCP command path to Pi. This establishes a configurable MCP client surface, not a verified Feynman MCP server endpoint callable by HSO.

Controls required:
- no arbitrary user MCP configuration in the HSO host;
- no Feynman access to generic HSO MCP tools;
- no repository write, deploy, credential, billing, messaging or governance side-effect tools;
- every optional external MCP server separately source-assured and allowlisted;
- HSO invokes one narrow adapter action with schema validation and bounded arguments;
- HACP checks exact server/tool/arguments/target/source commit and approval receipt where applicable;
- default deny and fail-closed behavior.

**Assessment:** configuration surface identified; per-tool permission review and live MCP boundary test NOT RUN. No direct MCP activation is authorized.

## 9. Telemetry and privacy assessment

Telemetry is enabled by default in inspected source and documentation. Feynman provides FEYNMAN_TELEMETRY=off and DO_NOT_TRACK=1 opt-out controls.

Documented telemetry includes command/workflow names, tool names, model/provider identifiers, token counts, durations, status, errors, error messages, stack traces, tail of Pi stderr and failed tool error text. The home folder is rewritten as "~", but other project paths can remain in error text.

Upstream documentation says prompts, model output, paper/document content and tool arguments are not sent. Source includes an explicit raw-text allowlist for error_message and pi_stderr. This is a privacy boundary that requires host-specific testing.

HSO requirements:
- set FEYNMAN_TELEMETRY=off and DO_NOT_TRACK=1 for every host invocation;
- configure Pi tracing/capture as metadata-only or disabled;
- inspect network egress during activation;
- verify no telemetry event is emitted;
- do not place confidential research text, sensitive source content or secrets in exception strings;
- record telemetry configuration digest in invocation receipt.

**Assessment:** fields and opt-out source-reviewed; HSO enforcement/no-egress validation NOT RUN.

## 10. Reproducible installation assessment

Positive upstream evidence:
- exact package provenance validation against source repository, workflow path, main ref and source commit;
- npm integrity comparison;
- cross-platform consumer-install checks;
- native bundle builds for all published targets;
- successful published-state verification.

Remaining HSO work:
- fetch and hash exact selected npm package bytes;
- create HSO-side SBOM and license report;
- verify package integrity in a clean container;
- validate process isolation, telemetry opt-out and allowed network egress;
- run supported task smoke tests;
- record package/toolchain/container digests and independent read-back.

**Assessment:** upstream CI checks PASS; HSO reproduction NOT RUN; overall reproducibility PARTIAL.

## 11. HSO source evidence ledger

| Source | Git blob SHA | Inspected scope |
|---|---|---|
| package.json | ef691ce528ac718d7441369f10598f99d6ef7f5e | Package identity, Node engine, scripts and dependencies |
| package-lock.json | 571e492767583a9c4a0130fbe811b9dd9544097e | Lockfile, resolved sources, integrity and license metadata |
| LICENSE | d2e419d1c424db3eae7c91b9da4c68e53573bbfc | MIT license text |
| README.md | 8005465d6bd2e33b647517e0055381a6c27463fb | Install, workflows, sources and telemetry summary |
| AGENTS.md | 5f816859bca083b01e37ca272c0285bc06b74337 | Agent roles, research scope and provenance rules |
| CONTRIBUTING.md | e5bb56de74c8c29db614b8f6741f090ce43ad76f | Runtime guidance and contributor checks |
| .nvmrc | df6ae3370f9f89272d88629c442cf554d6c1f9fb | Preferred Node version |
| .env.example | aa230cdc0451977b3dd847e766b2013aa163722d | Telemetry and provider configuration |
| install.sh | 52a51ed790357c035c6d22462fa810b2daa427b0 | Unix installer |
| install.ps1 | 01679756c660cd6c1923c2266caeef45ac29500c | Windows installer |
| npm-audit.mjs | 63b3146ca85c3cbcf76d3f395df78190aab32184 | Runtime dependency audit and advisory allowlist |
| verify-npm-provenance.mjs | 4f6fc59fe234ca1f0387466ebaf3df362e6427e5 | npm attestation/source-commit verification |
| npm-provenance.mjs | 0a9e69c0653a894a174abf79aa66c3ead7959116 | GitHub OIDC/SLSA provenance verification |
| posthog.ts | 9f024dc0500cf738b6c5faa7bbaf04942658aba6 | Telemetry default, fields, redaction and opt-out |
| launch.ts | 5edfd5690b44d59c11f3edb7e49d257a1345a4e5 | Pi child-process launch boundary |
| runtime.ts | 2b3c488492bbeb69f439207441dd39c1857968e7 | Child-process environment construction |
| configuration.md | a4f701e2060b09e12d1db7417682ee2e5f5e91ff | Config, MCP and telemetry documentation |
| publish.yml | f590b7c36aaccc41eaef9f67d4888d49499b2019 | Upstream publish/provenance workflow |
| check-pi-rpc.mjs | 018d5f1e45186f01b2cb5311ae8282b87cbcf65e | Upstream RPC load test, not HSO invocation evidence |

## 12. Blocker register

| ID | Finding | State | Required disposition |
|---|---|---|---|
| SA-01 | minimatch 11.0.9 has an upstream-allowlisted low advisory | OPEN | Upstream remediation or scoped GOV-01 risk acceptance after impact analysis |
| SA-02 | No independent SBOM or HSO vulnerability scan | OPEN | Generate and scan exact pinned package, retain evidence |
| SA-03 | Three dependencies have install lifecycle scripts | OPEN | Inspect source, conditions and side effects in isolation |
| SA-04 | Transitive license/notice obligations not fully reviewed | OPEN | Generate license report and inspect license/notice texts |
| SA-05 | MCP client surface is configurable; HSO route is not implemented | OPEN | Define adapter-only invocation and prove deny-by-default boundary |
| SA-06 | Telemetry opt-out not validated in HSO host | OPEN | Disable, inspect egress and verify absence of events |
| SA-07 | HSO clean installation has not been reproduced | OPEN | Install exact pin in isolated environment and retain receipts |
| SA-08 | Runtime support documentation and source/CI versions differ | OPEN | Reconcile Node support policy before HSO compatibility contract |

## 13. WP-01 completion decision

**WP-01 is not complete.** Source identity, release pin and upstream provenance checks have passed at the documentation/workflow-evidence level. Security, transitive license, local SBOM, installation lifecycle and HSO runtime controls remain partial or open.

WP-01 may close only when every blocker has a recorded result, owner, evidence link and disposition. A risk acceptance must identify the exact source pin and scope and does not apply to later releases.

## 14. References

- [Upstream repository](https://github.com/Companion-Inc/feynman)
- [Pinned commit](https://github.com/Companion-Inc/feynman/commit/334e3265291e200bff927f5408c9a44370b9b9ef)
- [v0.5.80 release](https://github.com/Companion-Inc/feynman/releases/tag/v0.5.80)
- [Publisher workflow run 47662164750](https://github.com/Companion-Inc/feynman/actions/runs/47662164750)
- [Upstream npm audit helper](https://github.com/Companion-Inc/feynman/blob/main/scripts/npm-audit.mjs)
- [GitHub advisory GHSA-3924-r96c-gp9w](https://github.com/advisories/GHSA-3924-r96c-gp9w)
- [OSV advisory record](https://osv.dev/vulnerability/GHSA-3924-r96c-gp9w)
- [HSO Plugin Descriptor Standard](../../docs/PLUGIN-DESCRIPTOR-STANDARD.md)
- [HSO Source Repository Onboarding](../../docs/SOURCE-REPOSITORY-ONBOARDING.md)
