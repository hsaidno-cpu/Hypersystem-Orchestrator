---
name: hso-bounded-engineering
description: Turn an approved HSMART–HSO request into a bounded engineering work package with exact repository, base SHA, allowed paths, verification plan and explicit non-goals.
version: 0.1.0
---

# HSO Bounded Engineering

Convert an explicitly authorized HSMART–HSO engineering request into a small, reviewable work package. This skill is a method, not a permission grant.

## Mandatory work-package contract

Define:
- WP ID and measurable outcome;
- exact target repository, branch and full base SHA;
- authority source and actions reserved for GOV-01;
- allowed file paths and explicit non-goals;
- change class and source/dependency inputs;
- test, security, CI and read-back plan;
- rollback/recovery method;
- acceptance criteria, including negative cases and receipt fields.

## Implementation rules

1. Do not modify a repository merely because it was mentioned. Confirm that the user authorized the specific implementation, target and operation.
2. Work on a dedicated branch based on the exact observed base SHA; do not work directly on the default branch.
3. Re-read the base SHA immediately before creating a branch or applying a patch. If it moved, re-evaluate scope and evidence.
4. Keep the patch within the path allowlist. Any additional path requires a scope review.
5. Reuse current architecture, validators and tests before introducing another framework, registry, database or execution path.
6. Add regression tests for behavior, schemas, security boundaries, state transitions and error paths.
7. Keep dependencies pinned and inspect lockfiles, licenses, provenance and checksums. Do not install unverified binaries.
8. Do not remove an existing check, source record, policy or artifact to make a build pass. Diagnose the underlying conflict.
9. Preserve negative findings and turn them into explicit work rather than hiding them.
10. Read back the final diff and full head SHA. Run validation against that exact SHA and retain CI receipts.

## Reserved operations

This skill never independently authorizes merge/approval, release publication, deployment, ruleset/secret/permission changes, credential provisioning, autonomy changes or destructive data operations.

For governance-sensitive writes, require an HACP Action Envelope bound to Action ID, target, exact base/head SHA, scope digest, required CI evidence, expiry and one-time nonce. GOV-01 approval remains human and action-specific. Any target, SHA, scope or evidence change invalidates the approval.

## Completion report

Return WP outcome, changed paths, full base/head SHAs, diff summary, tests, exact-head CI receipts, unresolved risks, rollback method and next bounded task. A draft PR is not merged work; a passing test is not production readiness.
