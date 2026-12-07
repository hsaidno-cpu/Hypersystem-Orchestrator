# HSAR-SOM remediation execution record

**Record status:** Draft technical evidence  
**Branch:** `feat/hsar-situational-orchestration-mesh-20261201`  
**PR:** #78 (Open, Draft, not merged)  
**Parent before this record:** `723b58315c1eb56c4bbefc210b389a53f4682b1f`

## Scope executed

1. Capability assertions are represented only as `CAPABILITY_CLAIMED`; assurance derives `CAPABILITY_EVIDENCE_VERIFIED` or `CAPABILITY_PERFORMANCE_VALIDATED` from signed, current, source-bound evidence.
2. A dangling, mismatched, duplicated or invalid evidence reference taints the whole capability claim. Only capabilities meeting the task's minimum assurance state contribute to verified coverage, team membership and collaboration.
3. Leadership handoff validates a strict prior receipt schema, receipt signature and digest, prior graph/task digests, prior decision ID, previous leader identity in prior and current component registries, current evidence and all six context-reference classes.
4. Handoff references resolve to event IDs and hashes in the existing HSO `AuditLog`. New decision receipts are HMAC-signed and the complete receipt payload is stored in the existing chain. The resolver commits the new leader only after reference reconciliation and successful ledger append; append failure rolls the returned leadership assignment back.
5. The resolver remains planning-only. It cannot invoke plugins, grant permissions, approve actions, change HSO routing, merge, release or deploy.

## Verification boundary

- Synthetic tests exercise evidence demotion, source/evaluation assurance, invalid and missing references, stale previous leader, forged/unanchored receipt, graph digest mismatch, unregistered leader, cross-component A-to-B handoff, ledger anchor and audit-append rollback.
- The HSO ledger is a local hash-chained JSONL log with fsync. This is not WORM, does not prove remote retention, and HMAC is symmetric rather than public-key non-repudiation.
- The current graph example is deliberately claim-only. No full ecosystem source population or trusted production source collector run is represented.
- Historical score calibration and host-native live invocation remain unrun. No live MCP/host invocation is part of this remediation.

## Governance state

PR #78 must remain Draft pending exact-head tests and GOV-01 review. No merge, deployment, ruleset change, credential activation or autonomy increase is authorized by this record.

## CI remediation note

The preceding run #517 on `16cf0a30dcf453bee319b572f1fdd7581f4b445b` reported two test failures:
- The partial-performance fixture removed an evaluation record but left its evidence reference dangling. The fixture now removes both, preserving the intended `CAPABILITY_EVIDENCE_VERIFIED` test.
- The audit-append rollback test expected the incumbent to appear among current-task eligible team members even though that incumbent did not meet the new task capability. The assertion now checks that the incumbent remains the leadership record and the proposed leader is not assigned `lead_orchestrator`.

The signed full-receipt ledger payload and the fixture corrections are later than that run. No exact-head Actions result is claimed until the current branch head has its own run.
