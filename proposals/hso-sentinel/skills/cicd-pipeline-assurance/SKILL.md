---
name: cicd-pipeline-assurance
description: Use when reviewing GitHub Actions, GitLab CI, Jenkins, Azure DevOps, build runners, workflow permissions, CI tokens, reusable actions, artifacts, OIDC trust, and deployment approvals for pipeline compromise and privilege-boundary risks.
---

# CI/CD Pipeline Security Assurance
## Mission

Evaluate CI/CD systems as privileged production infrastructure. Identify paths where untrusted source events, workflow expressions, reusable actions, runners, caches, secrets references, or artifact handling can cross trust boundaries.

## Required inputs

- Exact repository commit and workflow files.
- CI platform, runner types, reusable workflow/action references, and environment protections.
- Token permission declarations and OIDC trust policies.
- Artifact and cache flows, release/deployment workflow, and branch protection configuration.
- Staging test environment and non-secret synthetic fixtures.

## Assessment workflow

1. Enumerate workflow triggers and classify events by trust: internal pushes, pull requests, fork pull requests, issue/comment events, workflow reuse, tags, release events, and manual dispatch.
2. Inspect expression interpolation and data flow from PR titles, branch names, commit messages, issue bodies, labels, and artifacts into shell, scripts, environment variables, and action inputs. Report injection sinks without executing payloads.
3. Review permission minimization. Identify write-all tokens, unnecessary contents/packages/deployments/id-token permissions, persist-credentials behavior, and jobs that combine untrusted inputs with write privileges.
4. Pin third-party actions and reusable workflows to immutable commit references. Review ownership, transitive dependencies, release provenance, and update policy.
5. Review self-hosted runner isolation, ephemeral lifecycle, workspace cleanup, network egress, cross-repository reuse, container isolation, and access to host or cloud credentials.
6. Inspect OIDC subject/audience/issuer conditions and ensure cloud trust is bound to expected repository, ref, environment, and workflow identity.
7. Trace artifact and cache provenance. Verify producer/consumer binding, digest validation, retention, path handling, and protection from untrusted overwrites.
8. Review environment approvals, branch protection, required status checks, deployment gates, and bypass roles.
9. Run safe negative tests only in a dedicated staging repository with synthetic tokens and disposable runners. Examples: confirm fork-origin workflows cannot receive write permissions, unexpected inputs fail validation, and artifact digest mismatch stops deployment.
10. Record the exact workflow and configuration revision associated with each test.

## Required outputs

Create a workflow/event trust matrix, permission matrix, runner threat model, action pinning inventory, OIDC condition review, artifact/cache lineage, negative-test evidence, risk-ranked findings, and remediation diff suggestions.

## Safety boundaries

Do not dump secrets, steal tokens, abuse runner persistence, inject code into live workflows, bypass required approvals, or run untrusted pull-request payloads in privileged environments. Never modify production workflows, secrets, branch protection, or deployment policy without an independently authorized HACP Action and GOV-01 approval.

## Upstream research lineage

- Methodology reference only: [offensive-cicd-pipeline](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/cicd/offensive-cicd-pipeline/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `b3cbe34e94405efcc018bc8c9af19a2c8f11dfc0`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
