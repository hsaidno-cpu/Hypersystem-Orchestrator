# HSO Cloud Pilot — OCI Always Free

**Disposition:** DESIGN-ONLY / DRAFT IaC / NOT PROVISIONED / NOT DEPLOYED.

This directory contains the first provider adapter for the HSO HAO–HACP cloud pilot. The user's PC is an operator client only. HSO runtime services are intended to run on a cloud VM and remain operational when the PC is powered off.

OCI is the first deployment target, not an application dependency. HACP remains the sole owner of Action identity, canonical state, policy, approvals, evidence, verification and closure.

## 1. Account and region gate

The OCI tenancy does not exist yet. Do not run an infrastructure apply before all of the following are true:

1. The account owner completes Oracle's signup with accurate personal, contact and billing-verification information and accepts Oracle's terms directly.
2. The chosen home region is recorded. Recommended first choice: **Indonesia North (Batam), region identifier ap-batam-1**. Home region is immutable after signup.
3. OCI Console confirms the tenancy's A1 Always Free quota and a Compute Capacity Report confirms host capacity for VM.Standard.A1.Flex.
4. The exact image OCID is selected from an Always Free-eligible ARM64 Ubuntu image in that home region.
5. Budget/usage alerts and compartment quotas are configured.
6. HACP/GOV-01 issues a separate exact-scope infrastructure execution authorization.

A1 capacity is not guaranteed. An out-of-host-capacity response is not proof that the tenancy has no A1 entitlement; it means no host capacity was available for that request at that time.

## 2. Pilot envelope

| Resource | Pilot target | Guard |
| --- | ---: | --- |
| Compute | 1 × VM.Standard.A1.Flex | 2 OCPU / 12 GB RAM total, no second VM |
| Boot volume | 50 GB | Counts toward the 200 GB combined boot + block volume allowance |
| Additional block volume | None initially | Must be separately reviewed |
| Object Storage | None initially | Do not rely on it for offsite backups |
| VCN | 1 VCN + 1 subnet | No load balancer or NAT gateway in phase 1 |
| Public ingress | Disabled by default | Optional HTTP/HTTPS only after separate review |
| SSH ingress | Disabled by default | Optional exact operator IPv4 CIDR (/32), never 0.0.0.0/0 |
| Outbound | TCP 80/443, TCP/UDP 53, UDP 123 | No broad all-protocol egress rule |
| AI inference | External provider adapter only | No local LLM on this small VM |

The published A1 monthly free envelope is 1,500 OCPU-hours and 9,000 GB-hours. A single 2-OCPU / 12-GB instance in a 31-day month uses at most 1,488 OCPU-hours and 8,928 GB-hours. This leaves little margin for additional A1 instances; keep the tenancy's A1 allocation at or below the stated limits.

OCI's Always Free block-volume allowance is 200 GB combined, including boot volumes, and five total volume backups. The default boot volume is 50 GB. Keep the pilot at 50 GB until actual tenancy usage is verified.

## 3. Security posture

- No SSH from the public Internet by default. Keep admin_ipv4_cidr empty. If remote SSH is later enabled, use one operator-owned /32 and rotate the key after any suspected exposure. Prefer OCI Bastion or console-based access where available.
- Public web ingress is disabled by default. Do not set public_web_enabled=true until a DNS name, TLS plan, application hardening and GOV-01 change authorization are ready.
- The VM has an ephemeral public IPv4 address for outbound bootstrap access. Inbound is blocked by the custom security list unless an explicit ingress variable is enabled. Confirm any public-IP charge in the tenancy's current cost view before apply.
- SSH password authentication and root login are disabled by cloud-init.
- OCI API private keys, passwords, tenancy identifiers and state files must never be committed.
- Keep OCI API credentials in a local protected profile or secret manager. Do not paste private keys, card details, OTPs or passwords into GitHub issues or ChatGPT.
- This module does not create IAM users, API keys, DNS, certificates, backups, alert rules or billing budgets. Those are separate controlled steps.

## 4. Provider portability

- Provider-specific OCI resources live only under the oci directory.
- Application services must not call OCI APIs directly.
- Keep PostgreSQL 16 as standard PostgreSQL, with versioned migrations and portable dump/restore.
- Preserve HACP's engine-neutral Workflow Adapter. Do not select Temporal or Kestra as primary until the existing PoC/ADR is accepted.
- Use Docker Compose/systemd for this small single-node pilot; no Kubernetes.
- Build and test application images for both linux/arm64 and linux/amd64.
- Recreate the same logical deployment on a generic VPS provider without changing Action IDs, policy or approval contracts.

## 5. Local preparation

Create an API signing key and SSH key locally, outside the repository. Use Oracle's official instructions and the tenancy's own OCI config. Never commit private key material.

Copy oci/terraform.tfvars.example to oci/terraform.tfvars, then enter only the required OCIDs, fingerprint, local private-key path, home region, Always Free-eligible image OCID and public SSH key. The example file is committed; the real tfvars file is ignored by Git. The generated .terraform.lock.hcl must be committed after provider initialization to pin provider hashes and platform packages.

Run only non-mutating checks initially:

~~~sh
cd infrastructure/cloud-pilot/oci
tofu fmt -check
tofu init
tofu validate
tofu plan
~~~

Review the plan for any non-free resource, over-quota A1 shape, public ingress, extra storage, or unexpected resource. A clean plan is not permission to apply.

**Do not run tofu apply until state encryption and recovery are configured, cost/quotas are verified, and GOV-01 issues a separate exact-scope execution authorization.**

## 6. State, backup and rollback

OpenTofu local state can contain infrastructure identifiers and sensitive attributes. The first bootstrap therefore uses a local state file on an encrypted operator device, outside Git, with a separately encrypted backup. Do not store state in OCI Object Storage as the only copy. OpenTofu state encryption is a required pre-apply implementation gate; select and test the encryption key provider and recovery procedure before the first apply.

The VM must not be the only backup location for HACP data. Before HACP cloud deployment:
- define PostgreSQL logical and physical backup policy;
- encrypt backups before offsite transfer;
- store a recovery copy outside the OCI tenancy/account;
- prove restore to a clean non-OCI PostgreSQL 16 target;
- test instance replacement without losing the data volume or Action Ledger.

Rollback is infrastructure-as-code controlled and must be planned per resource. Do not destroy the instance or boot volume as a routine rollback if it contains the only copy of the Action Ledger. Prefer application rollback and instance replacement while preserving verified data backups.

## 7. Current blockers

- [ ] OCI account signup completed by account owner.
- [ ] Home region selected and recorded.
- [ ] Tenancy A1 service limits verified.
- [ ] A1 Compute Capacity Report verified.
- [ ] Exact ARM64 Ubuntu image OCID selected.
- [ ] OCI API user/key and local profile configured.
- [ ] OpenTofu state encryption and recovery tested.
- [ ] Cost alerts, quotas and budget guardrails configured.
- [ ] DNS/TLS and public ingress decision recorded.
- [ ] HACP GOV-01 exact-scope execution approval recorded.

References:
- https://signup.cloud.oracle.com/
- https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm
- https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm
- https://docs.oracle.com/en-us/iaas/Content/Network/Tasks/managingpublicIPs.htm
- https://docs.oracle.com/en-us/iaas/Content/Compute/Tasks/launchinginstance.htm
- https://opentofu.org/docs/language/state/encryption/
