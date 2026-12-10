# Founder Skill — GrowthForge Ownership & Capability Reconciliation

**Parent HSO owner:** `growthforge-business-os`  
**Master router:** `growthforge-orchestrator`  
**Founder Skill source:** `Jakeschincariol/founder-skill@fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**Decision:** integrate eleven methods as capability extensions under existing GrowthForge specialists; do not register a second Business OS.

## 1. Ownership rule

GrowthForge owns business-domain intent, orchestration and final business deliverables. Founder Skill supplies methods, checklists, perspective prompts and four reference executors. The Founder Skill package is neither the canonical source of GrowthForge nor a parallel orchestrator.

Each capability has exactly one primary GrowthForge owner. Other existing specialists may support with a defined handoff. A support relationship does not create a second owner, duplicate skill or automatic fan-out.

## 2. Eleven-skill responsibility crosswalk

| Founder Skill method | Primary GrowthForge owner | Supporting GrowthForge skill(s) | Reconciliation / boundary |
|---|---|---|---|
| `founder-board` | `business-strategy` | `growthforge-orchestrator`, `data-decision-intelligence` | Reuse board lenses for structured strategy challenge. Advisory output only; no approval or governance authority. |
| `founder-competitors` | `market-customer-intelligence` | `data-decision-intelligence` | Existing owner already covers competitor/substitute intelligence. Founder Skill contributes structured competitor mapping and objection synthesis. Every fact needs source/date/geography. |
| `founder-consumer` | `market-customer-intelligence` | `growth-experimentation-optimization` | Synthetic personas are hypothesis exploration only. Growth Experimentation designs a subsequent real-world test; it does not convert simulated responses into customer evidence. |
| `founder-pricing` | `product-offer-innovation` | `financial-modeling-unit-economics`, `growth-experimentation-optimization` | Pricing hypotheses are reconciled against cost/margin and then tested in the market. Van Westendorp output does not prove willingness to pay. |
| `founder-offer` | `product-offer-innovation` | `copywriting-conversion`, `financial-modeling-unit-economics` | Offer architecture belongs to Product & Offer. Copywriting expresses the offer; Finance validates delivery cost and margin. |
| `founder-cfo` | `financial-modeling-unit-economics` | `data-decision-intelligence` | The existing Finance specialist is primary owner of unit economics, break-even, cash flow and sensitivity. Data Intelligence supports evidence and diagnostics. |
| `founder-marketing` | `marketing-campaigns` | `content-studio`, `copywriting-conversion`, `brand-positioning` | Existing Marketing owns campaign/channel strategy. Content and Copywriting produce channel-native assets; Brand supplies positioning and voice. |
| `founder-brand` | `brand-positioning` | `copywriting-conversion` | Brand identity, positioning, voice and narrative already belong here. Trademark/domain availability remains an external verification task. |
| `founder-ops` | `operations-automation` | `customer-lifecycle-crm`, `customer-experience-community` | SOPs, supplier/process design and automation belong to Operations. Customer-facing lifecycle/service tasks hand off to their existing owners. |
| `founder-launch` | `marketing-campaigns` | `growth-experimentation-optimization`, `operations-automation` | Campaign/launch plan remains in Marketing; experiment design and result analysis belong to Growth Experimentation; day-of runbooks to Operations. A plan is not an executed launch. |
| `founder-plan` | `business-strategy` | `financial-modeling-unit-economics`, `business-documents-presentations`, `data-decision-intelligence` | Strategy owns the integrated plan; Finance owns computed projections; Business Documents turns verified inputs into a stakeholder deliverable. The upstream compiler is not an evaluator. |

## 3. Existing GrowthForge capabilities retained as canonical

The reconciliation was checked against the existing 18-skill GrowthForge instruction snapshot:

- `growthforge-orchestrator` — sole master router and coordinator.
- `business-strategy` — strategy, business models, plans and roadmaps.
- `market-customer-intelligence` — markets, customer research, personas and competitors.
- `financial-modeling-unit-economics` — financial projections and unit economics.
- `product-offer-innovation` — product, offer and pricing strategy.
- `marketing-campaigns` — campaign and launch strategy.
- `brand-positioning` — positioning, brand story and identity direction.
- `operations-automation` — SOP, operations and automation design.
- `data-decision-intelligence` — quantitative analysis, research synthesis and metrics.
- `growth-experimentation-optimization` — experiment and conversion optimization.
- `copywriting-conversion` — landing, sales and conversion copy.
- `content-studio` — editorial strategy and content operations.
- `sales-revenue-growth` — sales funnel and revenue growth.
- `customer-experience-community` — support, onboarding and customer experience.
- `customer-lifecycle-crm` — lifecycle state, CRM model and journeys.
- `business-documents-presentations` — proposals, reports and pitch decks.
- `learning-knowledge-products` — learning products and courses.
- `personal-growth` — personal development plans.

Founder Skill has no separate replacement for the last four domains and should not be stretched into them. Sales, customer lifecycle, customer experience, learning and personal growth remain owned by the existing GrowthForge skills.

## 4. Handoff and routing contract

1. Resolve the user's business request through `growthforge-orchestrator`.
2. Select the smallest sufficient primary specialist; never invoke all eleven Founder Skill methods by default.
3. Route to a Founder Skill method only as a method/resource extension of its primary GrowthForge owner.
4. Route cross-domain dependencies to the named supporting skill, with explicit input/output artifact and evidence class.
5. Preserve one source of truth per decision. If Founder Skill and GrowthForge outputs conflict, GrowthForge owns the business-domain deliverable while HSMART's evidence controls determine which claims are admissible.
6. An independent Evaluator Team review must not be performed by the same agent that authored the deliverable or executed the calculation.
7. GOV-01 retains human approval authority for consequential decisions.

## 5. Non-duplication / scope boundaries

- No new `founder-skill-business-os` or parallel top-level Business OS.
- No changes to GrowthForge's canonical source state or source repository ownership.
- No automatic migration that overwrites current GrowthForge instructions.
- No duplicate child registration merely because a method name differs.
- No final authority transferred to Founder Board, founder-plan or the compiler.
- No synthetic persona, simulated demand, generated quote or simulated price response promoted to a customer, market or experiment fact.
- No orchestration, CLI, MCP, HTTP or host-callability claim based solely on static skill instructions.

## 6. Status

The static ownership crosswalk is implemented in the HSO adoption branch. Runtime routing remains `INSTRUCTION_ROUTING_ONLY` until the named host is configured, indexed and independently tested. This document records capability ownership, not host activation.
