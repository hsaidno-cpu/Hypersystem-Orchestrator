# EDAE WP-01 — Source Identity & Branch-Head Resolution

**Status:** bounded engineering slice; implementation evidence only  
**Authority:** HSO/HACP retains orchestration, policy, Action Ledger and acceptance authority.  
**Scope:** read-only source-resolution contract and deterministic library. This is not a plugin, daemon, service, registry, ledger, or second orchestrator.

## 1. Objective

Resolve an authorized repository identity and branch head into an immutable, digest-bound receipt. A source may be described as current only when provider response authenticity, immutable repository identity, owner identity, branch authorization, exact commit SHA, and history evidence are established.

## 2. Identity model

- `repository_id` is the registered immutable provider repository identity and primary key.
- `resolved_repository_id` is the repository ID observed in the authenticated provider response. It must exactly match `repository_id`; mismatch fails closed as `IDENTITY_MISMATCH`.
- `owner_id` is the registered provider owner identity; `resolved_owner_id` is the owner identity observed in the provider response.
- An owner ID change or explicit transfer signal forces `IDENTITY_REVALIDATION_REQUIRED`. It must not be silently accepted as the same source.
- `repository_full_name` is mutable descriptive metadata. A name match alone never proves identity.
- `identity_verified` means the provider response itself was authenticated/validated by the adapter; it does not replace the explicit ID comparisons.

## 3. Authorization and resolution

1. Caller supplies an authorization-context reference. It is a reference only; no token, credential, cookie, or secret is accepted or emitted.
2. Caller supplies the authenticated provider's resolved repository ID and owner ID. Resolver compares them with the registered immutable identities.
3. Caller proves that the resolved branch is exactly the authorized branch.
4. Resolver validates the exact 40-character lowercase commit SHA.
5. Caller supplies ancestry evidence from an authoritative Git/provider operation.
6. Resolver emits a canonical receipt and SHA-256 evidence digest.

This library performs no network access. It consumes evidence supplied by a trusted adapter. It does not itself authenticate to a provider or prove that a caller's evidence is truthful.

## 4. History outcomes

| Relation | Meaning | Result |
|---|---|---|
| SAME | Resolved HEAD equals accepted source SHA | UNCHANGED / SOURCE_CURRENT |
| FAST_FORWARD | Accepted SHA is an ancestor of resolved HEAD | FAST_FORWARD / SOURCE_CHANGED |
| NON_FAST_FORWARD | Resolved HEAD is an ancestor of accepted SHA | NON_FAST_FORWARD / HISTORY_DIVERGENCE |
| DIVERGED | Neither commit is an ancestor of the other | HISTORY_DIVERGENCE |
| UNKNOWN | Ancestry cannot be established | HISTORY_UNVERIFIABLE |

`REF_REWRITE_SUSPECTED` is emitted only when a provider audit/event reference explicitly evidences a ref rewrite. Ancestry alone cannot prove a force-push or ref rewrite. Without provider audit evidence, do not claim one.

## 5. Fail-closed conditions

- Resolved repository ID differs from registered repository ID → `UNREADABLE / IDENTITY_MISMATCH`.
- Missing resolved repository/owner identity or unauthenticated provider response → `UNREADABLE`.
- Resolved owner ID differs from registered owner ID, or transfer is reported → `IDENTITY_REVALIDATION_REQUIRED`.
- Missing/invalid authorization context, denied authorization, or unauthorized branch → `AUTH_BLOCKED`.
- Unavailable branch → `BRANCH_UNAVAILABLE`.
- Missing/invalid HEAD or accepted SHA → `RESOLUTION_DEFERRED`.
- Missing or contradictory ancestry evidence → `HISTORY_UNVERIFIABLE`.
- Duplicate or out-of-order source event relative to the caller-provided observation watermark → `RESOLUTION_DEFERRED`.

A previous-observation watermark is only a local input to this pure resolver. Durable deduplication, replay protection, event ordering, and worker fencing belong to the canonical HSO/HACP event and Action Ledger path, not this library.

## 6. Receipt

The receipt binds provider and registered/resolved repository and owner identities, authorized/resolved branch, resolved HEAD, accepted source SHA, authorization-context reference, source event ID, observation and recording times, identity/authorization outcomes, ancestry relation, resolution outcome, reason code, resolver version, and an evidence digest.

The digest is SHA-256 over canonical JSON (UTF-8, sorted keys, compact separators) of all receipt fields except `evidence_digest`. The receipt is deterministic for identical inputs. Timestamps are supplied by the caller; the library does not read the clock.

## 7. Non-goals and authority boundaries

- No network calls, provider SDK, credentials, or secret handling.
- No database, schema migration, Event Manager, inbox/outbox, or Action Ledger integration.
- No continuous polling, webhook listener, scheduler, plugin packaging, or service runtime.
- No assessment acceptance, capability promotion, VERIFIED/HOST_VERIFIED transition, deployment, or host activation.
- No modification to the existing migration watchdog.
- No HSMART repository changes.

Operational integration remains blocked until canonical HACP event/Action Ledger prerequisites are implemented and independently accepted.

## 8. Test strategy

The standard-library `unittest` suite uses deterministic fixtures and tests unchanged and fast-forward sources, repository ID mismatch, owner ID change, unauthenticated identity, unauthorized source/branch, owner transfer, unavailable branch, missing SHA, non-fast-forward, divergence, unverifiable history, provider-audited ref rewrite, duplicate event, and out-of-order event. Tests make no network or repository writes.

## 9. Execution contract

Action: `GOV01-EDAE-WP01-HSO-20261227-01`  
Base: `e02786dcb48706d93c6b735d218e0bbfd7e833e2`  
Scope SHA-256: `2cb7d9858c67e19d2f1b4a5975491e58f55a56aab96aa7942f67094cbce669af`

Allowed paths:
- `contracts/edae-source-resolution.schema.json`
- `docs/EDAE-WP-01-SOURCE-IDENTITY-RESOLUTION.md`
- `tools/edae_source_resolver.py`
- `tests/test_edae_source_resolver.py`

No merge, deployment, database mutation, credentials/permissions change, main-branch write, or operational integration is authorized by this slice.
