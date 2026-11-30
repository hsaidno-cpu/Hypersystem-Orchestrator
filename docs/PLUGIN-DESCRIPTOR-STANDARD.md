# HSO Plugin Descriptor Standard

**Standard:** HSO-PDS-1.0.0  
**Effective snapshot:** 2026-11-30  
**Authority:** HSO parent registry; HSAR remains capability/anatomy authority; GOV-01 retains human approval authority.

## Purpose

Every HSO plugin must carry a portable, auditable descriptor bundle. A platform manifest such as `plugin.json` identifies a plugin to a host; it does not, by itself, document the orchestration contract, HSAR ownership, implementation boundaries, test evidence, or package integrity.

## Required package layout

```text
README.md
docs/
  CLI-MCP-GUIDE.md
  HSAR-SUPERHEAD.md
  VERIFICATION-STATUS.md
  CHECKSUM-STATUS.md
orchestrator.manifest.json
SHA256SUMS
```

If a capability has no CLI or MCP surface, the guide must say `NOT_PROVIDED`. Do not invent commands or advertise an untested transport.

## Six required artifacts

1. **README.md** — canonical identity, package version, source repository and immutable revision, purpose, capabilities, positive/negative routing triggers, ownership boundaries, handoffs, setup and limits.
2. **docs/CLI-MCP-GUIDE.md** — actual executable, runtime requirements, exact CLI commands, MCP transport/tools/resources/prompts, authorization/root constraints, host support matrix, side effects and approval requirements. Absent interfaces must be marked `NOT_PROVIDED`.
3. **docs/HSAR-SUPERHEAD.md** — proposed/accepted Superhead ID, master-skill identity, purpose, owner, in/out scope, subskill map, routing triggers, interfaces, handoffs, dependencies, relations to HSO/other Superheads, and truthful registry status. A descriptor is not proof of live HSAR registration.
4. **orchestrator.manifest.json** — machine-readable `schemaVersion`, `id`, `name`, `pluginKey`, `packageVersion`, owner/source/platform package, HSO and HSAR registration states, capabilities/subskills/interfaces/dependencies, verification, implementation limits, security boundary, governance and integrity fields.
5. **docs/VERIFICATION-STATUS.md** — exact package/release/source revision and date; commands, environment, actual results and evidence; separate package, test, host indexing, callability, invocation, deployment and independent acceptance states; unimplemented functionality, untested environments and blockers.
6. **docs/CHECKSUM-STATUS.md** plus **SHA256SUMS** — hash of the exact frozen release archive, filename, byte length, capture time and hashing tool; optionally per-file hashes. Reproducible verification must be documented.

A manifest hash, file-inventory fingerprint, Git blob SHA, or descriptor ZIP checksum is not a substitute for the package archive SHA-256.

## Canonical status vocabulary

- Registration: `NOT_REGISTERED`, `PROPOSED`, `REGISTERED`, `RETIRED`.
- Implementation: `DESIGNED`, `PARTIALLY_IMPLEMENTED`, `IMPLEMENTED`, `NOT_IMPLEMENTED`.
- Verification: `NOT_RUN`, `PASS`, `FAIL`, `BLOCKED`, `PARTIAL`, `STALE`, `NOT_APPLICABLE`.
- Host: `NOT_CONFIGURED`, `INDEXED`, `CALLABLE`, `INVOKED`, `HOST_TESTED`, `DEPLOYED`.
- Distribution: canonical values in `catalog/distribution-registry.json`.

Presence of a test file is not a test pass. Static validation is not live invocation. Local execution is not production readiness. Unknown data must be `null` or an explicit unverified state, not an inference.

## Governance

1. HSO owns ecosystem identity, registry, routing, provenance and distribution eligibility.
2. Each plugin owner owns its source, package and child documentation.
3. HSAR stores anatomy, capability identity and evidence; a manifest does not create a runtime route.
4. Source/package parity must be checked against immutable revisions.
5. Merge, deployment, registry promotion, credential provisioning, distribution-rights changes and autonomy increases remain subject to GOV-01.
6. Recompute checksums after every package change.

## Migration policy

The audit snapshot in `docs/PLUGIN-DESCRIPTOR-AUDIT-2026-11-30.md` records found evidence and gaps. Generated metadata snapshots do not authorize copying private plugin source into the public HSO parent. Canonical child packages must receive the six required artifacts through their own controlled release workflow.