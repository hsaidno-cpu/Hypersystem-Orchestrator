# Advanced Learning Architecture Baseline

**Document ID:** HSO-ADVLEARN-ARCH-001  
**Version:** 0.1.0  
**Status:** PROPOSAL ONLY / NOT RATIFIED  
**Source baseline:** HSO main `0a2945a5383249ce115efc9ce0ccc1eca61178b8`  
**Date:** 2027-01-02 (Asia/Makassar)

## 1. Purpose

Advanced Learning is a compositional ecosystem capability for transforming knowledge discovery into demonstrated, evidence-backed competency and verified capability evolution. It is not a new master orchestrator, a parallel control plane, or an independent source of operational authority.

## 2. Architecture decision

Compose existing specialist responsibilities:

- **Cortex Workbench:** knowledge discovery, source inspection, decomposition, concept mapping, dependency analysis, and analytical synthesis.
- **PBCA:** competency architecture, learning-path planning, learner goals, progression criteria, assessment design, and transfer-to-practice evidence.
- **GrowthForge:** business and product capability development, market/venture learning, and commercialization outcomes where the case requires that domain.
- **HSO/HACP:** one ecosystem control plane for intake, policy, routing, GOV-01 approval, Action identity/state, bounded dispatch, receipt reconciliation, independent verification, and closure.
- **HSAR:** capability anatomy, component identity, relationships, source lineage, and evidence lineage.
- **PRE/RPEDS:** strategic roadmap and milestone lifecycle. It does not replace operational Action state.
- **CEKES / Notion:** human-readable knowledge and evidence projection, not canonical operational authority.
- **Independent evaluator:** separate judgement for material acceptance.

No duplicate registry, master orchestrator, Action Ledger, policy engine, scheduler, or autonomous approval state is permitted.

## 3. Ownership matrix

| Concern | Owner | Boundary |
|---|---|---|
| Intake, orchestration, routing | HSO/HACP | Does not own learning-content truth |
| Action identity, approval, lifecycle | HSO/HACP | Sole operational authority |
| Knowledge discovery and mapping | Cortex | No approval or global routing authority |
| Competency and learning progress | PBCA | No HSO Action-state ownership |
| Business capability learning | GrowthForge | Not a universal learner-state authority |
| Anatomy and source lineage | HSAR | Does not execute learning sessions |
| Strategic milestones | PRE/RPEDS | Not the operational Action Ledger |
| Documentation/evidence projection | CEKES / Notion | Cannot override GitHub or HSO source-of-truth |
| Independent acceptance | Separate evaluator | Executor cannot self-certify |

## 4. Learning lifecycle

`INTAKE → DEFINE_OUTCOME → DISCOVER → RECONCILE → DECOMPOSE → MAP → DESIGN_PATH → LEARN → PRACTICE → ASSESS → VERIFY_TRANSFER → RETAIN → REASSESS / RECOMPOSE`

Every stage retains stable input/output identities, source revisions, evidence, counterevidence, assumptions, limitations, and responsible owner. Lesson completion or self-reported confidence is not proof of competency transfer.

## 5. Learning record boundary

Record at minimum:
- intended learning outcome and observable success criteria;
- learner-selected/approved scope and declared target;
- source/content identity, version, commit, digest, and rights status;
- prerequisite and concept relationships with explicit provenance;
- learning activity, practice task, assessment instrument, and rubric version;
- observed evidence, counterevidence, evaluator, confidence, and limitations;
- transfer-to-practice result and reassessment date, where justified;
- consent, purpose, access, retention, export, and deletion policy.

Begin with stateless/per-session evidence where feasible. Persistent learner state is a separate decision and requires explicit purpose and consent, access control, retention/deletion/export behavior, and privacy/security review. Do not persist merely for convenience.

## 6. 9E requirements

The canonical dimensions are E1 Effective, E2 Efficient, E3 Executable, E4 Evaluative, E5 Evolutionary, E6 Ethical, E7 Evidentiary, E8 Explainable, and E9 Enduring.

Critical authorization, rights, privacy, safety, integrity, and evidence failures are non-compensable. `NOT_MEASURED` is not `PASS`. A weighted score cannot conceal a failed hard gate. Automated enforcement must wait for the approved versioned 9E rubric, evidence rules, scales, and thresholds.

## 7. Capability maturity semantics

Keep these states distinct:

`DISCOVERED → DOCUMENTED → REGISTERED → CONTRACT_TESTED → HOST_ACTIVATED → INVOCATION_VERIFIED → INDEPENDENTLY_VERIFIED → OPERATIONAL → PERFORMANCE_VALIDATED`

Catalog presence does not prove callability. Schema tests do not prove host execution. A receipt does not itself prove independent acceptance.

## 8. ZERO WASTE

For every capability/finding/artifact, evaluate `REUSE`, `COMPOSE`, `INTEGRATE`, `EXTEND`, and `BUILD`. The selected disposition must be justified by evidence, ownership, rights, compatibility, effort/cost, risk, and outcome. Blocked, rejected, deferred, or deprecated items are not automatically discarded. This principle never overrides source-owner rights, legal restrictions, privacy, safety, or security quarantine.

## 9. Baseline evidence and open gaps

The source snapshot recorded Cortex Workbench (8 skill records), PBCA (9), and GrowthForge (18). Their distribution disposition was `snapshot_only`; the canonical source parity, rights, exact release alignment, host adapter activation, and runtime receipts were not established. HACP is the target authority boundary; do not infer that every HACP runtime gate is operational.

Required follow-up evidence: exact source pins, complete file inventories, license/rights assessment, reproducible package digests, adapter contract tests, named-host invocation, read-back, independent review, and approved 9E evaluation.

## 10. Governance and non-claims

This proposal does not authorize repository merge, deployment, credentials, permission changes, autonomy escalation, or persistent learner-state activation. Any consequential repository operation must bind GOV-01 approval to exact target, base/head SHA, paths/scope digest, CI evidence, expiry, and nonce.
