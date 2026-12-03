# Logo Analyzer — HSO Integration Contract

**Document status:** proposed integration on a stacked feature branch  
**Plugin version:** 0.1.1  
**Plugin Creator ID:** `plugins_6b10f92461e881919ec0336fb2a267a4`  
**Release ID:** `pluginrel_6b110156330c81918301a916a6c0ed16`  
**HSO route key:** `plugin.logo_analysis`  
**Required capability:** `plugin.skill.invoke.logo-analyzer`

## 1. Purpose and responsibility

Logo Analyzer is the logo-domain evaluation specialist in HSO. It examines a brand mark as a visual artifact and a strategic communication instrument. It can produce a structured audit across seven dimensions:

1. Visual anatomy: color, shape, typography, silhouette, alignment, balance, hierarchy, composition, layout, negative space, contrast, placement, and reproduction.
2. Meaning and semiotics: denotation, connotation, signifier/signified, icon/index/symbol, narrative, audience decoding, cultural context, and alternative readings.
3. Geometric construction: bounds, axes, symmetry, grids, radii, angles, spacing, proportions, tangencies, curves, stroke consistency, and optical corrections.
4. Golden-ratio hypotheses: explicitly defined candidate relationships measured against φ = 1.618033988749895, with relative deviation, uncertainty, and alternative explanations.
5. Originality/similarity screening: bounded searches of accessible sources, feature-by-feature comparison, provenance/date tracking, and qualitative risk classification.
6. Strategic fit: scored alignment against a supplied vision, mission, promise, audience, positioning, values, personality, markets, and use cases.

7. **Reverse Engineering Analysis (REA):** decompose an existing mark into visible layers, primitives, paths, negative spaces, spatial relationships, grid, construction order, style tokens and validation criteria. It is distinct from geometric measurement: geometry measures the observed mark; REA infers the simplest defensible construction model. It does not recover undocumented source history or promise pixel-perfect editable source from a flattened raster.

The plugin is an analysis workflow, not a logo editor or image-generation tool.

## 2. Skill topology

| Skill | Responsibility | Main output |
| --- | --- | --- |
| `logo-forensic-analysis` | Master workflow and evidence synthesis | End-to-end forensic report |
| `logo-visual-anatomy` | Visible form and practical design quality | Visual inventory, hierarchy, defects, reproduction risks |
| `logo-semiotics` | Meaning and audience interpretation | Symbol-reading table with alternative readings |
| `logo-geometry-golden-ratio` | Geometric measurement and φ hypothesis testing | Geometry map and ratio verdict |
| `logo-originality-screening` | Accessible-source similarity and provenance screen | Coverage statement, candidate comparisons, risk class |
| `logo-strategic-fit` | Alignment against confirmed brand brief | Weighted fit score with assessed-weight denominator |
| `logo-reverse-engineering-analysis` | Layer/primitive decomposition and reconstruction model | Component inventory, construction graph, normalized dimensions, build sequence, readiness and validation dossier |

Supporting references define evidence labels, scoring criteria, methodology, and the report schema. Full private skill bodies remain in Plugin Creator and are not mirrored into this public repository.

## 3. Evidence model

Every material claim is classified as one of:

- **OBSERVATION:** directly visible in the supplied asset.
- **MEASUREMENT:** reproducible calculation with input and method stated.
- **INTERPRETATION:** reasoned design or semiotic reading.
- **HYPOTHESIS:** unconfirmed intention or explanation.
- **EXTERNAL EVIDENCE:** source-backed information with URL and access date.

Confidence and importance are reported separately. A visually clear feature may support only a low-confidence interpretation. No designer intention may be invented.

## 4. Strategic-fit rubric

Strategic-fit scoring uses a 100-point rubric. Each dimension receives a score from 0–5 and a weighted contribution of `weight × score / 5`.

| Dimension | Weight |
| --- | ---: |
| Strategic promise and purpose | 25 |
| Audience resonance and recognition | 20 |
| Distinctiveness and category fit | 15 |
| Values and brand personality | 15 |
| Use-case versatility | 10 |
| Cultural and inclusion fit | 10 |
| Visual/verbal coherence | 5 |
| **Total** | **100** |

A dimension without sufficient brief evidence is `UNASSESSED`, not zero. The report must state the assessed-weight denominator. A normalized score may be shown only with its denominator and caveats. The suggested score bands are decision aids for this rubric, not validated universal industry norms.

If the brand brief is absent or incomplete, the plugin can still run a logo-only preliminary audit, but strategic fit must be `NOT ASSESSED — BRIEF INCOMPLETE`.

## 5. Geometric and golden-ratio safeguards

The golden ratio is a testable hypothesis, not a logo-quality requirement. For each candidate relationship, the workflow must:

1. Define dimensions or segments before calculating.
2. Report raw dimensions, ratio, φ reference, relative deviation, source asset, measurement method, and uncertainty.
3. Prefer vector/source geometry for exact claims. Raster-derived values are estimates.
4. Test simpler explanations such as integer ratios, modular spacing, baseline grids, typographic proportions, and optical alignment.
5. Reject arbitrary post-hoc subdivisions and decorative spiral overlays that do not follow the source construction.

Golden-ratio verdicts: `SUPPORTED`, `WEAK/COINCIDENTAL`, `NOT SUPPORTED`, or `NOT TESTABLE`. A match to φ does not prove design quality, deliberate intent, or commercial effectiveness.

## 6. Similarity screening and legal boundary

Similarity screening is not a legal plagiarism verdict, trademark clearance, copyright analysis, or proof of uniqueness. The workflow must:

- Record search date, tools actually used, query terms, geography/language when known, source URLs, and coverage limitations.
- Prefer official brand pages, trademark-office sources, original portfolios, and dated records over reposts and scraped galleries.
- Compare silhouette, motif, internal arrangement, proportions, negative space, lettering, color arrangement, market overlap, audience, territory, use context, and provenance.
- Distinguish generic shared ingredients from a matching unusual combination of distinctive features.
- Use evidence levels `E0` (not searched), `E1` (limited screen), `E2` (traceable match), and `E3` (corroborated concern).
- Use risk classes `LOW OBSERVED SIMILARITY`, `MEDIUM SIMILARITY CONCERN`, `HIGH SIMILARITY CONCERN`, and `INDETERMINATE`.

Never fabricate a plagiarism probability or originality percentage. Empty search results do not mean a mark is 100% original. High-risk cases should be referred for qualified, jurisdiction-specific intellectual-property review.

## 7. Reverse Engineering Analysis (REA)

REA uses the supplied logo to infer a plausible, reproducible construction system. Its dossier records source qualification, component/layer inventory, construction graph, normalized coordinate system, primitive/path hypotheses, dimension and style schedules, plausible build sequence, reconstruction readiness, validation plan, and unrecoverable unknowns.

It must not claim to recover the original designer's undocumented workflow. Raster-derived paths and coordinates are inferences or estimates; only source/vector evidence can support exact path-level claims. REA complements the geometry skill rather than duplicating the golden-ratio test.

## 8. HSO role boundaries

| Adjacent capability | Owner | Boundary |
| --- | --- | --- |
| General analytical methodology | SKILL ANALYZER | Supplies methods when needed; does not own logo-domain judgement |
| Independent quality judgement | Evaluator Team | Can independently review a completed report; Logo Analyzer does not certify itself |
| Technical anatomy of AI plugins | A.S.F.R.E.E | Owns plugin/skill/package technical forensics, not brand-mark interpretation |
| Controlled engineering lifecycle | Skill Developer Orchestrator | Owns implementation, tests, repository changes, and release preparation |
| Logo-domain audit | Logo Analyzer | Primary owner for visual, semiotic, geometric, similarity, brand-fit, and REA reconstruction analysis |

Logo Analyzer does not create or modify image assets, provide deterministic vector/CAD path inspection without suitable source data, or issue legal conclusions. REA distinguishes SOURCE-VERIFIED, VECTOR-OBSERVED, RASTER-MEASURED, VISUAL-INFERRED and INSUFFICIENT evidence tiers; READY / PARTIAL / NOT READY are reconstruction-readiness states, not quality grades.

## 9. HSO routing contract

The current declarative route is:

```json
{
  "task_type": "plugin.logo_analysis",
  "primary_owner": "logo-analyzer",
  "supporting_specialists": [],
  "action_id": "plugin.skill.invoke.logo-analyzer",
  "required_capabilities": ["plugin.skill.invoke.logo-analyzer"]
}
```

This route is not executable yet. The exact capability is intentionally absent from `catalog/hso-runtime-capabilities.json`. Runtime dispatch must fail closed with `BLOCKED_CAPABILITY` until all of the following are evidenced:

1. A canonical, authorized host adapter and endpoint.
2. Authentication and authorization scoped to this exact package and skill.
3. Host indexing/readback of the expected plugin version and skills.
4. A live exact-version invocation with a host-native receipt.
5. Independent verification of request scope, result digest, and recorded evidence.

No generic plugin-dispatch permission, MCP endpoint, credentials, or runtime capability is inferred from catalog registration.

## 10. Package and provenance record

- Plugin Creator URL: https://chatgpt.com/plugins/plugins_6b10f92461e881919ec0336fb2a267a4
- Plugin Creator ID: `plugins_6b10f92461e881919ec0336fb2a267a4`
- Version: `0.1.1`
- Current release: `pluginrel_6b110156330c81918301a916a6c0ed16`
- Package inventory: 13 files, including seven skills and three support references.
- 0.1.1 update-overlay ZIP SHA-256: `93c322fb35c72330ef49487d5eb74e378f605762388851339d3dfb48ba15ac9c` (seven-file overlay, not a full-package archive).
- Update-overlay ZIP size: 14508 bytes.
- Canonical child Git repository: NOT_IDENTIFIED.
- Source/package parity: NOT_COMPARED.
- Redistribution/license clearance: NOT_ASSESSED.
- Host indexing and invocation: NOT_VERIFIED / NOT_RUN.
- Independent acceptance: NOT_RUN.

HSO therefore registers the identity as a private metadata-only pointer and marks it `snapshot_only`, not installable.

## 11. Acceptance gates

| Gate | Acceptance evidence | Current status |
| --- | --- | --- |
| Package identity | Plugin Creator exact ID/version/release readback | PASS |
| Package inventory | All seven skill files and three references listed | PASS |
| Canonical Git source | Child repository and immutable commit | NOT_IDENTIFIED |
| Source/package parity | Per-file comparison | NOT_COMPARED |
| Rights | License and redistribution decision | NOT_ASSESSED |
| HSO catalog | Identity, snapshot pointer, count reconciliation | PROPOSED — PR #88 OPEN / DRAFT |
| HSO route | Declarative owner and required capability | DEFINED |
| Host capability | Authenticated adapter and exact scope | NOT_CONFIGURED |
| Live invocation | Exact-version host receipt | NOT_RUN |
| Independent evaluation | Separate review and acceptance record | NOT_RUN |
| Distribution | Cleared package and host-tested adapter | BLOCKED / SNAPSHOT_ONLY |

## 12. Repository integration

Current PR state at this documentation revision: PR #88 is OPEN / DRAFT and depends on PR #87, which is also OPEN / DRAFT and not merged. PR #88 must not be retargeted to `main` until PR #87 is resolved. The canonical Logo Analyzer child source repository remains NOT_IDENTIFIED; the parent-catalog reference is metadata evidence only and does not represent a linked canonical source.

This integration is proposed on branch `feat/logo-analyzer-hso-integration-20261203`, stacked on the Hyper-Orchestrator proposal branch because both proposals update the same catalog denominator and instruction snapshot counters.

The integration pull request must remain unmerged until its base dependency is resolved and GOV-01 reviews the exact head, all checks, source/rights state, and runtime evidence. It does not request deployment or increased autonomy.

Related records:
- HSO ecosystem architecture: https://github.com/hsaidno-cpu/Hypersystem-Orchestrator
- Parent dependency proposal: https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/pull/87
- HSO Universal Ecosystem Atlas: https://app.notion.com/p/42499868397f814cabfbd27e0f6a5485
- HSAR System Anatomy & Architecture Registry: https://app.notion.com/p/42399868397f81429e8ac321bdc33957
