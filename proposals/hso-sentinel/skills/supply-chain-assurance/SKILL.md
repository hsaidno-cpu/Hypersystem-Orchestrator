---
name: supply-chain-assurance
description: Use when assessing software, plugin, skill, dependency, build, container, or release supply-chain integrity. Covers dependency provenance, typosquatting risk, dependency confusion exposure, lockfiles, SBOMs, artifact integrity, signing, and upstream compromise indicators.
---

# Software Supply Chain Assurance
## Mission

Establish whether source, dependencies, build inputs, generated artifacts, and releases are identifiable, reproducible, attributable, and integrity-protected. Convert supply-chain attack methodology into preventive and detective assurance.

## Required inputs

- Canonical repository, exact commit and release/tag.
- Package manifests and lockfiles for every supported ecosystem.
- Registry configuration, namespaces, allowed registries, and dependency policy.
- SBOMs (CycloneDX or SPDX), build provenance, signature/attestation metadata.
- CI workflow definitions, builder identity, artifact locations, and approval rules.
- Authorized source and artifact scope. Do not request or use production credentials.

## Assessment workflow

1. Pin all repositories and artifacts to immutable identifiers. Record Git commit, tree/blob IDs, release digest, and acquisition time.
2. Inventory direct and transitive dependencies from manifests and lockfiles. Identify unresolved versions, floating ranges, unpinned URLs, duplicate packages, abandoned dependencies, and undeclared build tools.
3. Assess namespace and package-confusion exposure without publishing packages or attempting to capture namespaces. Compare package names, ownership, registry priority, scope configuration, and lockfile resolution deterministically.
4. Review typosquatting and dependency-substitution indicators using offline name similarity, owner changes, package age, release cadence, and unexpected maintainer transitions. Treat these as triage indicators, not proof of compromise.
5. Verify artifact provenance: builder identity, source commit, build recipe, dependency resolution, signing identity, attestation subject, and artifact digest. Distinguish signature validity from trust in the signer.
6. Inspect CI/CD build permissions, reusable workflows, runners, caches, release automation, and whether untrusted pull-request inputs can influence privileged builds.
7. Compare release artifacts with reproducible-build outputs where feasible. Record nondeterminism and unexplained file deltas.
8. Correlate package versions with a current, named vulnerability database and its timestamp. Keep advisory match, affected-version range, reachability, exploitability, and remediation as separate fields.
9. Produce an actionable remediation order based on exposure, criticality, reachability, exploit availability evidence, and compensating controls.

## Required outputs

- Source and artifact identity map.
- Dependency inventory and SBOM references.
- Registry and namespace policy review.
- Suspicious package/maintainer/release indicators.
- Signature and attestation verification results, including trust-root limitations.
- CVE/advisory matches with database timestamp and version-range rationale.
- Reproducibility result and unexplained-delta list.
- Remediation and revalidation plan.

## Execution limits

Do not upload test packages, claim namespaces, install candidate packages, run dependency lifecycle scripts, or execute untrusted build hooks during source assurance. Use offline metadata or a controlled mirror. Do not expose package registry tokens. A CVE match is not proof that the vulnerable code path is reachable; a clean SBOM is not proof that the build is uncompromised.

## Upstream research lineage

- Methodology reference only: [offensive-supply-chain](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/supply-chain/offensive-supply-chain/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `ecf5873a84c3221a5a813f70b898a7859c58555a`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
