# Advanced Learning — Work Packages

**Status:** proposed sequence; no implementation is authorized by this file.  
**Roadmap authority:** PRE/RPEDS for roadmap progression.  
**Operational Action authority:** HSO/HACP only, after HACP prerequisites and exact GOV-01 approval.

## Dependency graph

```text
WP-00 Baseline + ownership freeze
  └── WP-01 Source / version / rights reconciliation
        └── WP-02 Contract freeze + schemas + validators
              ├── WP-03 Cortex skill extensions
              ├── WP-04 PBCA curriculum/handoff integration
              └── WP-05 9E benchmark and evaluation corpus
                    └── WP-06 Stateless end-to-end composition slice
                          └── WP-07 Learner-state privacy and storage decision
                                └── WP-08 Persistence adapter (only if approved)
                                      └── WP-09 Named-host qualification + independent acceptance
```

## WP-00 — Baseline and ownership freeze

**Goal:** ratify architecture and authority boundaries.

Deliverables: approved architecture baseline; ownership matrix; primary routing rules; non-duplication assertions; exact source baseline; explicit non-goals.

Acceptance: GOV-01-approved artifact digest; no new plugin master, registry, Action Ledger, learner database authority, or state machine introduced.

Current: `DRAFT_COMPLETE_FOR_REVIEW`.

## WP-01 — Source, version, license and parity reconciliation

**Goal:** establish canonical source lineage for Cortex, PBCA and GrowthForge before altering skill bodies.

Deliverables: source owner confirmation; canonical repository IDs; exact commit pins; file inventory and content hashes; package version mapping; rights/license assessment; source-to-snapshot parity report.

Acceptance: every modified skill body traces to an identified authorized source; missing/ambiguous source or rights remains blocked; private package bodies are not copied into public HSO without authorization.

Current: `BLOCKED` by missing canonical source repository records and rights/release evidence.

## WP-02 — Contract freeze and deterministic validators

**Goal:** convert the architecture into versioned, testable contracts.

Deliverables: approved capability descriptor; concept graph and edge semantics; learner-state event model; Cortex↔PBCA handoff contract; 9E evaluation profile; JSON Schemas; semantic validator; positive/negative fixtures.

Acceptance: schema validity; deterministic serialization; reference resolution; DAG cycle detection for prerequisite edges; evidence requirements; no hidden aggregate score; hard-gate tests; contract compatibility review.

Dependency: WP-00 and WP-01. Current local draft tests are not canonical HSO CI.

## WP-03 — Cortex skill extensions

**Goal:** provide Deep Knowledge Discovery, Knowledge Gap Mapper, Knowledge Map Generator, Expert Mental Model Extractor, Interdisciplinary Bridge Builder and Adversarial Question Generator as extensions of existing skills.

Deliverables: updated `understand-anything` and `study-remember` procedures; specialist skill bodies only where source owner approves; tests for claim typing, map structure, expert-model boundaries, bridge evidence and question calibration.

Acceptance: source-grounded outputs; no fabricated expert consensus; no unsupported cross-domain transfer; no premature answer leakage in interactive mode; regression tests preserve existing commands.

Dependency: WP-01, WP-02.

## WP-04 — PBCA curriculum and handoff integration

**Goal:** convert Cortex outputs into learner-specific plans and observable competency development without changing PBCA ownership.

Deliverables: Cortex→PBCA handoff mapping; curriculum template; deliberate-practice integration; simulation/transfer/evaluation linkage; clear distinction between conceptual knowledge and behavioral competence.

Acceptance: baseline, plan, practice, simulation and real-context transfer are separate evidence types; skill proficiency is context-bound; no reading-only mastery claim.

Dependency: WP-02, WP-03.

## WP-05 — 9E benchmark and independent evaluation corpus

**Goal:** define a reproducible test set for every dimension and its hard gates.

Deliverables: benchmark topics across STEM, humanities, business and systems; golden concept maps; adversarial question sets; cross-domain bridge gold/negative pairs; privacy/rights/safety corpus; evaluation rubric; counterevidence examples.

Acceptance: each 9E dimension has evaluation questions and observable evidence; mandatory negative cases have no false accept; independent evaluator is not the author/implementer.

Dependency: WP-02, WP-03, WP-04.

## WP-06 — Stateless composition vertical slice

**Goal:** demonstrate the full learning workflow without persistent learner data.

Deliverables: one named-host workflow run: intake → Cortex discovery/map/question → PBCA path composition → learner interaction → assessment → output/evidence receipt.

Acceptance: exact host/version; request/response conformance; traceable skill/adapter versions; successful positive and negative cases; read-back digest; no claim of cross-session persistence.

Dependency: HACP prerequisites, WP-03, WP-04, WP-05.

## WP-07 — Learner-state privacy and storage decision

**Goal:** settle whether and how learner state may persist.

Deliverables: data inventory; purpose and lawful basis; explicit consent UX; data owner; canonical store decision; access roles; RLS/access tests; encryption; retention/deletion/export; backup/recovery; threat model.

Acceptance: signed data-owner decision; consent/revocation tests; deletion and export/read-back tests; no sensitive/unnecessary fields; no duplication of HSO Action Ledger or Notion/CEKES evidence authority.

Dependency: WP-00, WP-02, WP-06.

## WP-08 — Persistence adapter (conditional)

**Goal:** implement cross-session state only after WP-07 passes.

Deliverables: isolated learner-state adapter; event append/read APIs; idempotency and concurrency behavior; recovery and retention jobs; state migration/versioning.

Acceptance: duplicate writes idempotent; concurrent updates detected/merged according to explicit policy; deletion actually removes/invalidates data in all designated stores; independent read-back; access denial tests; audit evidence.

Dependency: WP-07. If storage is not approved, remain `EPHEMERAL_CONVERSATION` and close this package as `DEFERRED_NOT_REQUIRED`.

## WP-09 — Host qualification and independent acceptance

**Goal:** establish actual capability and operational claims.

Deliverables: source/adapter/host/version pins; runtime receipts; exact-head CI; benchmark results; 9E profile; residual risks; independent evaluator report; GOV-01 decision record.

Acceptance: applicable 9E dimensions evidenced; non-compensable gates pass; host execution verified; independent review and exact-scope approval recorded. No autonomous merge/deploy/permission change.

Dependency: WP-03 through WP-06; WP-08 only if persistence is claimed.

## Prioritization by reuse and value

1. Reuse existing Cortex commands, PBCA learning lifecycle, GrowthForge learning products and HSO registries.
2. Extend `understand-anything` and `study-remember` rather than fork them.
3. Add only the four narrowly-scoped specialist methods: gap map, knowledge map, expert mental models, interdisciplinary bridges.
4. Keep learner state ephemeral until governance and storage acceptance are complete.
5. Build a stateless named-host vertical slice before introducing persistence.

This sequence optimizes evidence and capability value, not plugin count.
