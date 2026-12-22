# CHSCAO — HSAR Capability Activation Superhead

**Document ID:** HSAR-SUP-CHSCAO-001  
**Version:** 0.1.0-DRAFT  
**Status:** PROPOSED / NOT FORMALLY ACCEPTED  
**Role:** Contextual Capability Activation Superhead  
**Plugin Creator:** USER / PRIVATE v0.1.0  
**Plugin ID:** `plugins_6b29f885c9bc8191b68d578bf77ec313`  
**Release ID:** `splugrel_6b29f888b02081919dce5a186bb8f7ed`  
**Canonical source repository:** NOT IDENTIFIED  
**HSAR component ID:** HSAR-COMP-85 (numeric registry ID 85)  
**HSAR Component Registry:** REGISTERED_PROPOSED — lifecycle Proposed; formal superhead acceptance PENDING  
**HSO dispatch / host invocation:** NOT CONFIGURED / NOT VERIFIED

## 1. Purpose

CHSCAO is proposed as the **HSAR Capability Activation Superhead**: the cross-cutting intelligence role that interprets a task's natural-language intent and permitted context, discovers relevant HSAR and ecosystem capabilities, evaluates contextual fit and eligibility, and returns a minimal, explainable specialist activation proposal.

"Superhead" denotes a capability-domain leadership role, not a second global or case master orchestrator.

## 2. Why HSAR needs this role

HSAR already has six primary forensic spearheads in its accepted v0.3.0 operating contract, a primary `hsar-orchestrator` for HSAR case-level workflow, HSAR-SOM for evidence-bound situational leadership, domain superheads including Multifunctional Fullstack Developer Orchestrator, and specialist methods such as HFSCI, 9E, evidence assurance, runtime activation and recovery.

CHSCAO fills the upstream **contextual discovery and activation intelligence** responsibility. It identifies which capabilities may be relevant before the evidence and leadership qualification layers decide which can actually participate.

## 3. Placement in the authority hierarchy

```text
User goal and permitted conversation context
                 |
                 v
CHSCAO — contextual candidate discovery, affinity, eligibility diagnostics
                 |
                 v
HSAR-SOM — source/performance evidence qualification and proposed leadership
                 |
                 v
HSO/HACP — independent route acceptance, policy, canonical Action/Plan/DAG,
           authorization binding, dispatch, audit and closure
                 |
                 v
hsar-orchestrator — accepted HSAR case workflow and specialist coordination
                 |
                 v
Primary spearheads, domain superheads and specialist skills
                 |
                 v
Evidence, 9E assurance, receiving-domain acceptance and HSO verification
```

This is a conceptual authority flow, not evidence that the current private CHSCAO package can invoke these components at runtime.

## 4. Responsibility ownership

| Responsibility | CHSCAO | Existing owner |
|---|---|---|
| Natural-language intent/context interpretation for capability selection | Owns | Host and HSO provide permitted context |
| Candidate discovery and contextual affinity | Owns proposal | Canonical capability/source registries remain with HSAR and source owners |
| Positive/negative trigger evaluation | Owns proposal | Source owner controls descriptor meaning |
| Minimum sufficient specialist candidate set | Owns proposal | HSAR-SOM and HSO independently validate downstream |
| Evidence-qualified leadership selection | Does not own | HSAR-SOM |
| HSAR case lifecycle | Does not own | `hsar-orchestrator` |
| Global route acceptance, Action Ledger and dispatch | Does not own | HSO/HACP |
| Policy, permissions and human approval | Does not own | HSO/HACP and GOV-01 |
| Domain correctness and acceptance | Does not own | Receiving-domain authority |

## 5. Relationship to HSAR's existing superheads and spearheads

- The six primary forensic spearheads remain unchanged. CHSCAO is **not a seventh forensic spearhead** and does not replace any member.
- `hsar-orchestrator` remains the HSAR case controller once the task has been accepted into an HSAR case workflow.
- HSAR-SOM remains the evidence-bound leader resolver. A relevance score, user prompt or CHSCAO proposal cannot promote a claimed-only capability into a qualified leader.
- Multifunctional Fullstack Developer Orchestrator remains the engineering-domain superhead. CHSCAO may discover and propose it when a task needs software/IT/AI engineering.
- HFSCI remains the comparative-intelligence spearhead. CHSCAO may surface it for comparison/benchmarking tasks.
- A.S.F.R.E.E, CREO, SKILL ANALYZER, SDO, Evaluator Team, SYSDEV and other specialists retain their existing responsibility boundaries.

## 6. Invocation and evidence contract

For each candidate, preserve canonical capability ID and owner; descriptor revision, source URI and digest; requested/observed versions; positive and negative trigger evidence; affinity rubric/version and component signals; source, registration, indexing, discoverability, callability and smoke-test state; permissions, host and dependency readiness; decision class; concise reason codes and evidence references. A real invocation receipt is required before any invocation claim.

A high affinity score is not permission. Missing identity, source, host capability or authorization fails closed.

## 7. HSAR 9E obligations

Every substantive activation proposal is assessed across all nine dimensions independently:

- **E1 Effective:** correct specialist set for outcome and scope coverage.
- **E2 Efficient:** latency, tokens, tool calls, candidate fan-out and reviewer burden against a declared budget.
- **E3 Executable:** named host, catalog/index, callability, permissions, dependencies and invocation evidence.
- **E4 Evaluative:** fixed positive/negative/compound/ambiguous fixtures, gold labels and independent review.
- **E5 Evolutionary:** versioned descriptors, rubric and model changes; regression before adoption.
- **E6 Ethical:** purpose limitation, least privilege, privacy, source rights and human authority.
- **E7 Evidentiary:** source identity, revisions, digests, decisions and receipts.
- **E8 Explainable:** operational reasons for activation, suppression, abstention or block; no hidden chain-of-thought disclosure.
- **E9 Enduring:** bounded retry, checkpoint, recovery, compatibility and graceful degradation.

No averaged 9E score may conceal a critical hard-gate failure.

## 8. Maturity and acceptance gates

| Gate | Acceptance evidence | Current state |
|---|---|---|
| Superhead architecture | Responsibility map and non-duplication boundary | PROPOSED IN HSO PARENT |
| Canonical HSAR component identity | HSAR-COMP-85 current registry record; Lifecycle Proposed | REGISTERED_PROPOSED; formal acceptance PENDING |
| Package/source authority | Canonical Git source, license/rights and exact source/package parity | NOT_IDENTIFIED |
| Capability descriptors | Versioned profiles and negative triggers | PACKAGE INSTRUCTIONS PRESENT; CANONICAL REGISTRY NOT VERIFIED |
| Runtime adapter | Named host, auth scope, catalog and dispatch interface | NOT_CONFIGURED |
| Host activation | Per-skill indexed/discoverable/callable/smoke-test receipts | NOT_RUN |
| Benchmark | Frozen gold set, matched baseline, calibration/holdout and independent report | NOT_RUN |
| Formal HSAR acceptance | Existing governance decision and acceptance record | PENDING |

## 9. Non-negotiable invariants

1. HSO/HACP remains the sole global master control plane and canonical Action lifecycle.
2. CHSCAO creates no second Action Ledger, scheduler, policy decision point, identity provider or approval authority.
3. HSAR-SOM remains a separate evidence-bound leadership resolver; CHSCAO does not relax its source/performance qualification.
4. The six forensic spearheads and existing domain superheads retain their accepted responsibilities.
5. Package presence, registry projection and a proposed superhead identifier do not prove invocation, deployment or acceptance.
6. No autonomy, policy, permission, credential, merge or deployment escalation follows from this registration.

## 10. Source and status history

- 2026-12-22: CHSCAO private Plugin Creator package v0.1.0 created and read back; ten skills verified at package level.
- 2026-12-22: HSAR Component Registry record HSAR-COMP-85 created (Entity Type Orchestrator; Lifecycle Proposed; Maturity Packaged; Runtime Not Run; Evidence Partially Supported). This registers the proposed identity in the canonical anatomy registry; it does not constitute formal superhead acceptance, runtime activation or production readiness.
