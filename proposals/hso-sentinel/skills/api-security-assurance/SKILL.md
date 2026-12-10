---
name: api-security-assurance
description: Use when assessing REST, GraphQL, gRPC, or WebSocket APIs for authentication, authorization, object and function-level access, excessive data exposure, input validation, rate limiting, SSRF boundaries, and secure API configuration.
---

# API Security Assurance
## Mission

Verify API security properties across REST, GraphQL, gRPC, and WebSocket interfaces. Prioritize authorization invariants and data isolation, not merely endpoint reachability.

## Required inputs

- Written authorization and exact API/staging target.
- OpenAPI, GraphQL schema, protobuf definitions, route inventory, and version.
- Authentication flows, role/tenant model, object ownership rules, and synthetic test accounts.
- Rate-limit contract, expected error behavior, and sensitive-data classification.
- Explicitly allowed endpoints, methods, request rates, and time window.

## Assessment workflow

1. Build an API inventory and map each endpoint to identity, role, tenant, object, operation, data sensitivity, and expected authorization decision.
2. Review authentication: session/token lifetime, issuer/audience, key rotation, MFA requirements, refresh/revocation, and error handling.
3. Review object-level authorization (BOLA/IDOR) using synthetic accounts and records. Verify user A cannot access or mutate user B's synthetic objects.
4. Review function-level authorization (BFLA), tenant boundaries, administrative routes, and mass-assignment controls. Compare expected role matrices against actual responses.
5. Check data minimization and property-level authorization. Confirm responses expose only fields required by the caller's role and purpose.
6. Review input validation and parser consistency across content types, duplicate parameters, path/query/body values, and serialization formats. Do not use destructive or data-exfiltration payloads.
7. Assess rate limits, resource quotas, pagination, batching, query depth/complexity, timeouts, and abuse controls using bounded synthetic requests.
8. Review CORS, CSRF where browser credentials apply, security headers, TLS, error messages, schema exposure policy, and version retirement.
9. For GraphQL, inspect resolver-level authorization, depth/complexity limits, introspection policy, aliases/batching quotas, and subscription authorization.
10. For gRPC and WebSockets, inspect metadata authentication, message-level authorization, origin policy, session expiry, reconnect behavior, and per-message size/rate constraints.
11. Validate SSRF and outbound-request controls by inspecting allowlists, DNS/IP normalization, redirect policy, and metadata-address blocking. Do not probe cloud metadata services.
12. Preserve only redacted request/response evidence and synthetic identifiers.

## Required outputs

Deliver an endpoint control matrix; authentication and authorization test cases; object/role/tenant matrix; data exposure findings; rate-limit and schema controls; safe negative-test receipts; and residual-risk list.

## Safety boundaries

Use only owned or explicitly authorized staging targets, synthetic records, and bounded rates. No credential stuffing, brute force, exploitation of third-party APIs, sensitive-data extraction, denial-of-service, or production mutation. A `403` response in one case does not prove all object and function paths are authorized correctly.

## Upstream research lineage

- Methodology reference only: [offensive-api-security](https://github.com/SnailSploit/Claude-Red/blob/6196ba7464662de34e8744d359f175d1a7bca530/Skills/api/offensive-api-security/SKILL.md)
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Git blob object ID: `b8dbb433bc509f790c209bf78e6cb01f17466f37`
- Derivation status: HSO-authored defensive reconstruction; no upstream `SKILL.md` body is copied into this skill.
- Rights status: source methodology reference; file-level rights review remains tracked in WP-01.
