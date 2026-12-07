---
name: cloud-security-assurance
description: Use when reviewing AWS, Azure, or Google Cloud environments for IAM privilege boundaries, identity federation, storage exposure, logging, serverless configuration, container identity, network controls, and cloud posture drift.
---

# Cloud Security Assurance
## Mission

Assess cloud control planes and workloads for least privilege, configuration integrity, identity isolation, data protection, and auditability. Use read-only posture review by default.

## Required inputs

- Cloud provider, account/subscription/project identifiers and owner approval.
- Read-only assessment role and exact permitted account/resource scope.
- IAM policies, trust relationships, organization policies, and environment classification.
- Asset inventory, network diagrams, data classification, logging/retention policy, and deployment templates.
- Provider API versions and the date of configuration export.

## Assessment workflow

1. Inventory accounts, subscriptions, projects, regions, identity providers, workloads, networks, storage, databases, serverless functions, containers, and managed services.
2. Review IAM principals, roles, policy inheritance, wildcard permissions, privilege escalation combinations, cross-account trust, service identities, and dormant credentials. Do not retrieve secret material.
3. Inspect federation trust conditions: issuer, audience, subject, tenant, repository/ref/environment constraints, session duration, and role assumption boundaries.
4. Review public exposure of storage, databases, snapshots, secrets metadata, container registries, and management endpoints. Do not download customer data or secret contents.
5. Review network segmentation, security groups/firewall rules, private endpoints, egress, DNS, and metadata-service protections from configuration.
6. Review logging and detection coverage: control-plane audit logs, object access, identity events, policy changes, alert routing, retention, and tamper resistance.
7. Assess encryption configuration, key ownership, rotation, access separation, backup protection, and data residency policy.
8. Review serverless execution roles, event triggers, environment-secret references, package provenance, and function-to-function permissions.
9. Assess Kubernetes/container identity and workload boundaries, privileged settings, host namespaces, mounted service tokens, and cloud metadata protections from manifests.
10. Compare current state with approved infrastructure-as-code and detect configuration drift.
11. Correlate relevant assets with current advisories/CVEs where a supported scanner and current vulnerability data are available. Record database source and timestamp.
12. Deliver prioritized control gaps and safe remediation proposals.

## Required outputs

Provide a cloud asset/scope inventory, IAM privilege matrix, federation trust review, exposure matrix, logging coverage map, encryption/key controls, IaC drift list, CVE/advisory matches if actually run, evidence manifest, and residual risk.

## Safety boundaries

No credential harvesting, role assumption beyond the read-only assessment role, persistence, destructive changes, data exfiltration, or active probing of cloud metadata endpoints. Never claim a cloud environment is secure from a static configuration snapshot alone.

## Upstream research lineage

- Methodology reference only: [offensive-cloud](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/cloud/offensive-cloud/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `2d374ac19bb2032d9720c21e309c6b6dfd79d8c4`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
