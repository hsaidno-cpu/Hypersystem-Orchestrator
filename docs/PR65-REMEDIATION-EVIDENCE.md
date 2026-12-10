# PR #65 Remediation Evidence

**Base SHA:** `bee743a3ba7c6e533b9600b5eaa8935ed8ff45c2`  
**First remediation head:** `384c8b265352251cc3056287510a24ebcf3a6b0a`

## P1 controls

- Package CI is checked against a host-pinned workflow policy and GitHub Actions run plus jobs API. It binds numeric repository ID, canonical repo, head repository ID, workflow path, branch, allowed event, exact run ID/URL, head SHA, completion/conclusion, and each required job.
- A.S.F.R.E.E policy pins repo ID `1464069866`, workflow `.github/workflows/pre-rpeds-host-adopt.yml`, branch `main`, event `workflow_dispatch`, required job `accept-release`, run `46037511347`, SHA `e71d367a0ba837ae5eeaed0323d58ca70c4bcdb0`.
- Runtime `VERIFIED` requires Ed25519 proof bound to host, event, release, artifact digest, runtime identity, deployment, invocation, nonce, freshness and passing live tests. Unique host+nonce and host+invocation pairs block replay.
- No runtime key is auto-enrolled; until separately governed key enrollment, `VERIFIED` fails closed.
- HTTP integration tests run the actual handler through `Deno.serve` for `GET /artifact`, `GET /latest`, `POST /adoption`, `POST /reconcile`, and OIDC-only `POST /attest`; a negative route case rejects an unregistered runtime key.
- OIDC verifier uses its signed token without requiring `PRE_RELEASE_VERIFIER_TOKEN`; HMAC/Vault is fallback only.

## Migration / rollback

- V2 stores host-specific CI policy and run/job provenance.
- V3 stores the Ed25519 runtime key registry and append-only runtime evidence, with a SQL trigger for `VERIFIED`.
- Combined down migration deactivates V3, revokes active keys, restores V2 receipt/host snapshots, disables CI policy, and retains classification/run/attestation/audit evidence. It records rollback time and snapshot.
- PostgreSQL 16 CI rehearsal applies V2/V3, validates PACKAGE_ACCEPTED classification, deactivates and rolls back, then checks the legacy receipt and evidence ledgers. Only an exact-head passing workflow is proof.

## Vercel status blocker

Combined statuses at `384c8b265352251cc3056287510a24ebcf3a6b0a` showed both Vercel contexts failed. Provider comments cite `api-deployments-free-per-day` (more than 100 deployments/day). No check is bypassed or forged green. Required failures block readiness.

## Governance boundary

Source/test/migration files only. No production migration, Edge deployment, credential provisioning, runtime key enrollment, reconciliation, auto-adoption, ruleset changes or merge. Historic receipt data and evidence ledgers are preserved. Independent security review must be supplied by a reviewer other than the remediation author.

**State remains BLOCKED until exact-head CI, PG16 rollback rehearsal, required status checks and independent review pass.**
