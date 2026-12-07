# Vetta v0.6.42 Source Assurance

**Status:** PARTIAL — do not promote to PASS.  
**Source pin:** openvetta/open-vetta@1b5b313b8b875d2f5c853170cb2fcdd8b99c8c3f  
**Release:** v0.6.42, published 7 December 2026.

## Verified source facts

- The lightweight Git tag points to the exact source commit above.
- Git tree: 9d86fc1730a8ef98f9ce99b4e270daf7e924703c.
- GitHub reports commit verification verified=false, reason unsigned.
- GitHub release API reports immutable=false.
- Desktop package version: 0.6.42; root package version: 0.55.3.
- Package manager pin: bun@1.3.14; Node engine: >=20.0.0.

## Lockfile-derived inventory

Exact bun.lock blob: 87cc399058dc633967429eafea2aba5cf8722b0b.

- 62 workspaces
- 3,319 locked package entries
- 3,257 SHA-512 integrity values
- 3,155 resolved package tarball URLs
- 3,154 tarball URLs on registry.npmmirror.com
- 8,075 dependency edges represented in the source BOM
- 60 unresolved peer dependency references

A root metadata mismatch is present: package.json says open-vetta, while the lockfile root workspace says pi-monorepo.

SBOM: bom.cdx.json. This is lockfile-derived, not a scan of the final desktop/CLI binary. The lockfile does not contain SPDX license declarations.

## Release asset digests

GitHub provides publisher-declared SHA-256 metadata for 25 release assets. Those digests have not been independently recomputed from downloaded bytes. Per-asset metadata is preserved in source-assurance.json.

## Third-party license inventory

The upstream NOTICE names pi-mono (MIT), Codex CLI (Apache-2.0), bubblewrap (LGPL-2.0-or-later), PP-OCRv5 (Apache-2.0), python-build-standalone (PSF), Node.js (MIT), taste-skill (MIT), Hallmark (MIT) and Cowart as an external source example described as not bundled. It also refers broadly to additional dependencies whose licenses remain with their packages.

## Open findings

1. Unsigned source commit.
2. Non-immutable GitHub release.
3. No independent byte-level hash verification of the selected installer.
4. Incomplete dependency license inventory.
5. open-vetta versus pi-monorepo root name mismatch.
6. 3,154 resolved tarballs use registry.npmmirror.com; trust and integrity policy need independent assurance.
7. 60 peer dependency references are not present in the lock graph; classify their optional/required status.
8. No binary-aware SBOM for the final platform installer.

## Decision

Do not install or redistribute Vetta binaries on the strength of this report alone. Exact source pin, release mapping, source dependency graph and publisher-declared asset digests are recorded. Independent binary re-hashing, trusted provenance, full license analysis and reproducible build evidence remain open.
