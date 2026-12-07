# HSO Rust Foundation — R0

**Status:** implementation candidate; not yet independently verified or accepted as PASS.  
**Work package:** `HSO-WP-RUST-FOUNDATION-001`  
**Scope:** toolchain, minimal Cargo workspace, dependency governance, CI, security checks, SBOM, provenance, and same-platform reproducibility.  
**Non-goals:** contract validation (R1), evidence validation (R2), policy enforcement (R3), runtime supervision (R4), network services, Python bindings, credentials, or action authorization.

## Toolchain

The toolchain is pinned to Rust `1.100.1` in `rust-toolchain.toml`, with the minimal profile plus `rustfmt` and `clippy`. The version is intentionally an exact release rather than a moving `stable` channel.

## Workspace and dependency policy

The root Cargo workspace contains only `crates/hso-rust-foundation`. The crate starts with **zero third-party dependencies**. This is deliberate: R0 should prove the toolchain and supply-chain controls before importing Tokio, Serde, PyO3, Maturin, Tonic, or any other runtime/library.

`Cargo.lock` is committed. `deny.toml` makes the source, license, advisory, duplicate-version, and wildcard-dependency rules explicit. Any new dependency requires a reviewed manifest/lockfile diff, source and license assessment, advisory review, and refreshed SBOM.

## Local verification

Run from the repository root:

```bash
rustup toolchain install 1.100.1 --profile minimal --component rustfmt --component clippy
cargo +1.100.1 fmt --all -- --check
cargo +1.100.1 clippy --workspace --all-targets --locked --offline -- -D warnings
cargo +1.100.1 test --workspace --all-targets --locked --offline
cargo +1.100.1 build --workspace --locked --offline --release
bash scripts/rust/check-reproducible-build.sh
```

The CI additionally installs pinned releases of `cargo-deny`, `cargo-audit`, and `cargo-cyclonedx`; runs dependency-policy and RustSec checks; emits a CycloneDX 1.5 SBOM; records SHA-256 digests; and creates GitHub artifact attestations for the release binary and SBOM when the workflow runs in the source repository.

## Reproducible-build boundary

The reproducibility check builds two clean source archives of the same exact commit using the same pinned compiler, runner OS/architecture, release profile, and `SOURCE_DATE_EPOCH`. It normalizes source paths with `--remap-path-prefix` and compares the resulting executable bytes.

A PASS here means byte-identical outputs within that pinned build environment. It does **not** claim cross-operating-system or cross-architecture reproducibility. Any change to compiler, runner image, target triple, build flags, or source commit requires a new recorded comparison.

## Security and provenance limits

- `cargo deny` and `cargo audit` inspect the Cargo dependency graph and RustSec advisory data. They are not general-purpose source-code, secrets, malware, or binary vulnerability scanners.
- R0 has no third-party Rust dependencies, so a clean dependency scan is evidence of an empty declared dependency graph, not proof that the whole HSO repository is secure.
- The SBOM is generated from the Cargo manifest/workspace; it is not a full SBOM for Python, TypeScript, SQL, containers, or other HSO components.
- Build provenance attests the workflow-produced subject and source/build context. It does not prove semantic correctness or confer execution authority.
- Human approval, HACP authorization, and runtime execution remain outside this crate.

## R0 acceptance evidence

R0 may be considered for PASS only after the PR workflow completes and the resulting evidence is read back from GitHub: exact head SHA, CI job results, reproducibility hashes, dependency/security outputs, SBOM artifact, provenance verification, and independent review. A local compile or this document alone is insufficient.
