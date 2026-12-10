---
name: api-abuse-assurance
description: Use when evaluating transactional APIs and multi-step business workflows for state-machine violations, idempotency failures, race conditions, quota and pricing invariants, webhook trust, pagination consistency, and abuse cases that ordinary endpoint scanning may miss.
---

# API Abuse & Business-Logic Assurance
## Mission

Identify broken business invariants in API workflows. Validate that a sequence of individually valid requests cannot create an unauthorized financial, identity, quota, or workflow outcome.

## Required inputs

- Business process and state-transition diagrams.
- API contract, roles, tenant model, pricing/discount/refund rules, and quota definitions.
- Staging environment with synthetic users, products, balances, and webhook destinations.
- Explicit transaction volume, concurrency limits, and reset/rollback procedure.

## Assessment workflow

1. Translate business rules into explicit invariants: ownership, allowed state transitions, price totals, currency consistency, inventory limits, entitlement, quota, approval, and idempotency.
2. Map each operation to preconditions, postconditions, side effects, and actor permissions.
3. Test workflow ordering with synthetic records: skipped steps, duplicated transitions, stale state, out-of-order callbacks, and replayed idempotency keys.
4. Check concurrency-sensitive paths with bounded test concurrency and disposable data. Confirm that a transaction cannot be applied twice, overspend, double-refund, oversubscribe inventory, or bypass a one-time action.
5. Review JWT/API-key scope and claims at gateway and service layers. Confirm both layers enforce the same tenant, audience, role, expiry, and authorization decision.
6. Assess webhook authentication, replay protection, signature verification, timestamp windows, secret rotation, allowlisted destinations, and idempotent processing.
7. Review pagination, batching, retries, and bulk operations for authorization consistency, quotas, and partial-failure behavior.
8. Check error and retry paths for inconsistent state, orphaned resources, duplicate billing, and hidden side effects.
9. Record business impact using synthetic scenarios and the exact application build.
10. Provide remediation tests that assert the invariant remains true under retries and concurrency.

## Required outputs

Produce a business-invariant register; state-machine transition table; abuse-case catalog; synthetic test IDs; concurrency and idempotency receipts; impact assumptions; and remediation/regression tests.

## Safety boundaries

Use non-production systems and synthetic financial or identity data only. Do not perform real purchases, refunds, chargebacks, quota exhaustion, credential attacks, or unauthorized webhook redirection. No high-volume race testing. Any active test must be bounded and explicitly authorized.

## Upstream research lineage

- Methodology reference only: [offensive-api-abuse](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/api/offensive-api-abuse/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `8b7aa8d67a5be2d46b7c31e35f98be31a747a284`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
