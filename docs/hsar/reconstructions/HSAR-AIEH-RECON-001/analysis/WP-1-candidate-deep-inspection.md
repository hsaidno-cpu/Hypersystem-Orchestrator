
# WP-1 — Candidate Deep Inspection: AI Engineering Hub

**Work item:** HSAR-AIEH-RECON-001  
**AIEH source pin:** patchy631/ai-engineering-hub@042aeb5067384981eeba6a07fa882f436bb1660d  
**HSO review base:** bab0665e817487f68274cb6dc93b15be6bef9440  
**Review class:** source, manifest, dependency, configuration, data-flow and test-structure inspection  
**Overall WP-1:** PARTIAL-COMPLETE / static review only  
**No candidate was installed, executed, benchmarked, or activated.**

## Executive conclusion

The eight candidates are not eight ready-to-integrate capabilities. They are a mixed set of UI patterns, engineering-agent demos, skill guidance, memory/retrieval pipelines, notebooks, and hosted document services. Their value is in decomposable methods and reference patterns. HSO should reconstruct only bounded pieces behind its existing capability ownership and HACP policy/authorization control plane.

| Candidate | Main value to preserve | Key blocker / risk | WP-1 disposition |
|---|---|---|---|
| open-agent-builder | Graph editor, node schemas, streaming events, workflow visualization | Approval defaults to approved; approval identity is not bound; MemorySaver is in-memory; license unknown; no tests/scripts | PARTIAL / UI and graph pattern only; source reuse HOLD |
| build-code-harness | Explore → plan → edit → test agent loop; E2B isolation idea | Terminal input() approval; raw pytest path interpolation; overwrite tool; external E2B dependency | PARTIAL / bounded HACP-controlled harness design |
| hugging-face-skills | Skill frontmatter, packaging, generated agent index, HF domain procedures | Local subtree lacks LICENSE/NOTICE; mixed upstream-derived and unique skill text; destructive link script; remote mutating operations | PARTIAL / packaging conventions and method decomposition only |
| context-engineering-workflow | Multi-source context aggregation, RAG/memory adapters, CrewAI flow | Milvus collection dropped on init; Zep thread deleted on init; hosted data transfer; default-user model; Python >=3.13 | PARTIAL / adapter pattern only; destructive lifecycle blocks reuse |
| eval-and-observability | RAGAS testset generation, Opik trace/dataset/evaluation flow | Notebooks contain large historic outputs; hosted OpenAI/Opik data; no executed or reproducible benchmark in this review | PARTIAL / evaluation protocol reference |
| trustworthy-rag | Cleanlab TLM score/reasoning paired with RAG answers | Model/provider score is not truth proof; hosted PDF parsing and model calls; benchmark/calibration absent | PARTIAL / secondary signal only, never independent truth gate |
| rag-sql-router | SQL/RAG intent routing, document tool separation, query workflow | Free-form SQL box reaches database query path without obvious policy validation; Cleanlab fallback is soft; hosted Codex/OpenRouter | PARTIAL / routing concept only; SQL execution must be rebuilt as read-only policy-bounded HACP tool |
| groundX-doc-pipeline | Document ingestion/parsing adapter and parser-evaluation flow | Hosted document transfer; temporary files created with delete=False; shared Opik dataset is cleared/repopulated; provider/data residency and retention unresolved | PARTIAL / parser benchmark candidate only |

## 1. open-agent-builder

### Entrypoints and composition

- Next.js / TypeScript application with graph editor, Convex data layer and Clerk identity integration.
- Main graph implementation: open-agent-builder/lib/workflow/langgraph.ts (blob 82f20ae006ae861977a56e108c05d7a488087991, 1,506 lines).
- API surfaces include workflow execution, streaming, LangGraph execution/export/import, resume, and approval CRUD.
- NPM package manifest: open-agent-builder/package.json (blob 93c2451d1ccb30c26bc3cc00c0552f5f4eb65e1f); lockfile has 1,126 package entries.

### Approval, identity and state

- langgraph.ts:120 creates a new MemorySaver; compile at line 301 uses the same in-process checkpointer. This is ephemeral memory, not durable persistence after process replacement.
- langgraph.ts:976 has a TODO to save approval state to a database. At line 994, the pending approval handler returns resumeValue or an approved default.
- app/api/workflows/[workflowId]/resume/route.ts:135 supplies an approved fallback when resumeValue is missing.
- app/api/approval/[approvalId]/route.ts:54-66 accepts userId in the request body and persists it as the resolver; the route does not establish the authenticated resolver identity itself.
- convex/approvals.ts:75-145 implements approve/reject with optional caller-supplied userId and no visible ctx.auth/owner binding on these mutations. Resolved-approval cleanup at lines 182-204 removes historical approval records after 24 hours.
- The streamed execution endpoint has a TODO to persist execution state for resume capability (execute-stream/route.ts:227).

### Tests, dependency and rights

- Exact pinned tree contains no tests/, __tests__ or scripts/ paths for this project, although package scripts refer to test/script locations.
- package-lock.json contains 1,126 package entries and multiple license families, including MIT, Apache-2.0, ISC, BSD-3-Clause and LGPL variants. A few entries lack license metadata. No transitive license/CVE scan was run.
- AIEH README describes this source as a fork/derivative of firecrawl/open-agent-builder. Upstream GitHub metadata reports no declared license; upstream main LICENSE and NOTICE endpoints returned 404. The bundled AIEH subtree also has no LICENSE/NOTICE.
- Development script kills processes listening on ports 3000/3001 before startup; copying that behavior into shared developer environments can terminate unrelated work.

### Reconstructable value and boundary

Preserve node/edge schemas, editor interaction patterns, execution event vocabulary and streaming UI concepts. Rebuild approval with authenticated owner identity, explicit action/scope binding, durable state and append-only audit. Missing/invalid resume payload must fail closed. HACP remains the sole executor authorization boundary. Do not copy the whole application or any approval implementation.

**Decision:** high-value UI/graph patterns; security and license HOLD for source reuse.

## 2. build-code-harness

### Entrypoints and dependencies

- Main: build-code-harness/code_harness.py (blob 0d0e78dd665bccd4f5ef85719fc31b60bd490384, 209 lines).
- Demo project: workspace/account.py (blob 589935404b897a9e9fb1de7e3102262befdde41a); pytest tests: workspace/tests/test_account.py (blob 679db5e08cf28558f88105d2d011ece50d1b4474, five test functions).
- pyproject.toml requires Python >=3.11; uv.lock pins 161 packages.
- Uses CrewAI agents, FileRead/FileWriter/DirectoryRead tools, optional E2B shell/Python sandbox, OpenRouter model config, CrewAI memory and checkpoint files.

### Execution and approval

- Without E2B_API_KEY, sandbox tools are not defined; there is no automatic unsandboxed test fallback. This is a useful fail-closed pattern.
- run_tests(path) at code_harness.py:41-45 constructs a shell command string, pytest followed by the supplied path. A model-controlled path containing shell metacharacters could alter the command; accept a fixed/validated test target or use argv-based execution.
- The write tool is FileWriterTool and is documented to overwrite. Any future HSO tool must write to an isolated patch/worktree and produce diff/evidence before persistence.
- require_approval at lines 163-169 waits for CLI input(). It is not GOV-01/HAP-01: no Action ID, exact repo/base/head SHA, scope digest, evidence digest, expiry, nonce or authenticated principal.
- README human_input=True similarly describes terminal confirmation, not a governed approval contract.

### Reconstructable value and boundary

Preserve the explore-plan-edit-test loop, distinct test runner, no-sandbox/no-execution behavior and per-task checkpoint concept. Route every mutating action through HACP, use per-action scoped ephemeral sandbox with outbound network restriction, pass argv arrays, and generate patch/diff + test receipt. Checkpoint storage must be isolated, encrypted as needed, and retained under policy.

**Decision:** reusable method; no code execution or adoption until HACP, sandbox and approval contract are explicit.

## 3. hugging-face-skills

### Packaging and project content

- Nine local SKILL.md definitions use YAML frontmatter, a name, description, task routing instructions and referenced scripts/docs.
- Root extension includes plugin/marketplace descriptors, four GitHub workflows, a deterministic generate_agents.py, and link-skills.sh.
- Scripts include Hub API/CLI calls, data upload, evaluation, model training, paper indexing, Trackio and GGUF conversion.
- Subtree uses Hugging Face tokens and remote Hub mutation operations (create/update/upload/delete), plus Hugging Face Jobs/GPU workloads.

### Script and action safety

- scripts/link-skills.sh:14-16 removes PROJECT_ROOT/.claude/skills using rm -rf before rebuilding links. The target is fixed relative to the project in the current script, but deletion is still an unguarded destructive operation. Require canonical path validation, expected marker, dry-run and explicit confirmation.
- generate_agents.py:150,195 writes generated files. Preserve deterministic generation, but require diff preview and avoid overwriting manual edits.
- convert_to_gguf.py:94-121 uses apt-get to install build tools and later clones/builds llama.cpp through subprocess. The observed flow does not establish an immutable upstream commit pin; build must use immutable commit, checksum, sandbox, package allowlist and provenance receipt.
- HF CLI/evaluation/jobs scripts can mutate remote Hub state and use HF_TOKEN; they are not read-only catalog operations. Must be HACP-gated per target repo and action.

### Test and rights boundary

- Local hugging-face-evaluation/scripts/test_extraction.py is present, but no test suite was executed.
- Upstream huggingface/skills is Apache-2.0 at an upstream commit predating the AIEH pin. The local subtree has no LICENSE/NOTICE, includes modified/renamed skill text and two additional unique skills; two frontmatters refer to missing LICENSE.txt.
- Do not register nine AIEH skill definitions as canonical HSAR skills until path-by-path provenance, attribution and license review has been completed.

### Reconstructable value and boundary

Preserve frontmatter conventions, manifest-driven skill packaging, generator pattern and metadata validation. Keep external HF commands as separately scoped adapters with token redaction, read-only defaults and HACP authorization for publish/delete/train actions.

**Decision:** packaging pattern is a promising research input; copied text and scripts remain provenance/security gated.

## 4. context-engineering-workflow

### Entrypoints and data path

- Streamlit app: app.py (blob 1a8c892b73b529dbf9e7e8e2edbdc1faf230342a, 720 lines).
- Core flow: CrewAI flow → agents/tasks → TensorLake document parsing → Voyage embeddings → Milvus retrieval → Zep memory → Firecrawl search / LLM generation.
- Runtime dependency pin: Python >=3.13, uv.lock with 199 packages.
- Config and API keys cover TensorLake, Voyage, OpenAI, Zep and Firecrawl.
- Flow state defaults user_id to default_user; the Streamlit app uses fixed demonstration user/thread IDs. This does not demonstrate multi-tenant ownership or isolation.

### Destructive lifecycle

- src/rag/retriever.py:10-13 drops an existing Milvus collection when constructing the retriever.
- src/memory/memory.py:23-30 deletes the existing Zep thread then creates a new thread.
- Both operations occur on object initialization. This makes normal restart/reconstruction destructive to previously stored retrieval or memory state.
- Document parsing/retrieval and memory calls send user data to multiple hosted services. No HSO-compatible data classification, residency, retention/deletion contract or tenant-isolation proof is provided.

### Reconstructable value and boundary

Preserve adapter interfaces, source aggregation pattern and explicit retrieval/memory stages. Never drop an existing collection or delete a conversation as a constructor side effect. Create versioned namespaces, use idempotent upsert, lifecycle-aware retention/deletion, tenant scoping, provider consent and a read-back audit. Python >=3.13 should stay outside HSO core until compatibility is justified.

**Decision:** source adapter/retrieval pattern only after destructive lifecycle and privacy controls are redesigned.

## 5. eval-and-observability

### Evidence shape

- README describes an Opik + LlamaIndex RAG demonstration.
- demo.ipynb (blob 43439265dae041e0490b7520cc11f233f561b83e) has 46 cells, 21 code cells, existing execution counts and stored outputs. It downloads a sample essay, creates Opik traces, creates/updates a dataset, and calls evaluation metrics for hallucination, answer relevance, context precision and context recall.
- data_gen.ipynb (blob 18f4c084fc5418b8eae20472bec54c8ae03c1769) has 17 cells and very large historic outputs (~13 MB); it combines local Ollama generator/critic models with RAGAS testset generation and writes a CSV.
- Notebooks were parsed and inspected but not executed by this review. Existing execution counts and outputs are historical artifact state, not reproduction evidence.
- Example data includes a long third-party essay; its content rights must be resolved before redistribution as a bundled benchmark corpus.

### Reconstructable value and boundary

Preserve testset generation, dataset/versioning and metric composition as an evaluation protocol. Rebuild as deterministic HSO Evaluator Team/PRE fixtures: named dataset version, exact model/provider/version, prompt hash, ground truth, trace IDs, evaluator calibration, raw metrics and signed receipt. No hosted trace upload without data classification/consent.

**Decision:** protocol reference only; no runtime acceptance claim.

## 6. trustworthy-rag

### Data path and limitations

- Streamlit app receives a PDF, creates a temporary file, sends it to LlamaParse, then sends RAG query context to Cleanlab TLM / model provider.
- app.py:40 constructs CleanlabTLM with CLEANLAB_API_KEY; lines 72-86 write and parse uploaded PDF; line 163 queries the RAG engine; line 203 displays a trustworthiness score.
- utils.py:20-21 extracts trustworthiness_score and explanation from model response metadata.
- main.ipynb (blob 216873410441e3e509c98cb1d37b1c0561680562) has 15 cells with historic execution metadata and an absolute local PDF path; no fresh execution occurred.
- A provider-generated trustworthiness score is an auxiliary model signal, not an independent check of factual truth, provenance, citation entailment, or policy compliance.
- Hosted parsing and LLM calls move document content outside local runtime; classification/residency and consent are not addressed by the demo.

### Reconstructable value and boundary

Preserve score + explanation as one evidence feature only. Calibrate against human/ground-truth labels, report false-positive/false-negative behavior, retain retrieval citations and independent correctness evaluation. Never allow model score alone to mark an HSAR claim VERIFIED or override security policy.

**Decision:** secondary evidence signal only; no independent truth/acceptance authority.

## 7. rag-sql-router

### Entrypoints and dependencies

- Streamlit app.py (blob 6a85d418c6bdba9c64d2a950d295b129148cd779, 780 lines), tools.py (blob 78fd86363a0653303dd86ed38549269a509d99af, 276 lines) and workflow.py (blob 936418bf21112489953739680a4a2ac225bccba8, 224 lines).
- Python >=3.12; uv.lock contains 192 packages.
- Stack includes SQLite / SQLAlchemy, LlamaIndex NL-to-SQL, Docling, Milvus, Cleanlab Codex and OpenRouter.
- App has a custom SQL text area at app.py:334 and passes content to pd.read_sql_query at line 340. The shown path has no SQL parser/allowlist/read-only transaction guard. This exposes the demo database query surface to arbitrary user-authored SQL.
- Tool setup uses NLSQLTableQueryEngine; document vector collection is created with overwrite=True (per-session collection naming should still be checked for collisions).
- Codex validation is optional; tools.py:248-256 falls back to the initial RAG response when validation fails or Codex is unavailable. It is not a fail-closed approval or correctness gate.
- Notebook uses placeholder API keys in source text; not credentials, but secrets must be supplied externally.

### Reconstructable value and boundary

Preserve intent routing and the separation of document and structured-data tools. Rebuild SQL through read-only credentials, table/column allowlists, query parser/AST rules, parameter binding, row/time limits, tenant scoping, query hash, audit and negative tests. Treat Codex as a secondary evaluator, not an execution permission mechanism.

**Decision:** routing concept only; current SQL execution path is not suitable for HSO.

## 8. groundX-doc-pipeline

### Entrypoints and data path

- Streamlit app.py (blob c6d75281b0e0bd0dbf499c1b7edee9062c253db0), groundx_utils.py (blob d6b0fb32400baf2cbbc9d531429df9faa31edc5c), evaluation_geval.py (blob e6f92dd92bd06a199c792dce4b589deddce5d179), CLI run_evaluation_cli.py (blob db6603f1376fad4bc3d9511fafe29d1b0681ceea).
- Python >=3.8.1. Requires GroundX hosted API; app also calls local Ollama; evaluator calls OpenAI and optional Opik.
- Uploaded documents are ingested to GroundX and X-Ray JSON is fetched back using returned URL. Data residency, provider retention, access controls and deletion policy are not specified.
- app.py:236 creates NamedTemporaryFile(delete=False); cleanup of that file is not demonstrated in the inspected processing path.
- groundx_utils.py:109,130 fetches X-Ray URLs using requests without an explicit timeout at call site.
- evaluation_geval.py:245,282 clears a named Opik dataset and repopulates it. This may erase prior run data if the dataset is reused; use immutable per-run dataset identity instead.

### Reconstructable value and boundary

Preserve parser adapter interface, process-status polling and a benchmark adapter. Introduce approved data classes, provider residency consent, per-file data identifiers, bounded timeout/retry, secure temp cleanup, deletion/retention receipts, immutable benchmark datasets and explicit tenant/user auth. Do not send HSO user documents to GroundX/OpenAI/Opik by default.

**Decision:** parser benchmark candidate only; hosted service boundary requires privacy/security acceptance.

## Cross-candidate dependency and test readiness

- No single AIEH virtual environment is viable: sampled minimum Python requirements range from >=3.8.1 to >=3.13, with different UV/NPM package graphs.
- Lockfiles are useful reproducibility evidence but do not make those projects one product; selected pinned graphs are 161, 199 and 192 UV packages plus 1,126 npm package entries.
- Open Agent Builder has no project-local test or scripts directory in the pinned tree, despite package scripts referring to them.
- Build Code Harness has a five-test demo fixture under workspace/tests, but those tests were not executed.
- Hugging Face skill subtree contains a test_extraction.py file, but no workflow or test was run in this review.
- The remaining six candidates are primarily notebook/demo apps or lack a verified project-local automated test suite in the pinned tree. No test status is inferred from a README.

## WP-1 findings to carry into remediation

| ID | Priority | Candidate | Finding | Required conversion |
|---|---|---|---|---|
| AIEH-WP1-01 | CRITICAL | context-engineering-workflow | Milvus collection dropped at retriever construction | Non-destructive versioned collection lifecycle; no constructor drop |
| AIEH-WP1-02 | CRITICAL | context-engineering-workflow | Zep thread deleted at memory-layer construction | Stable thread IDs, retention policy and explicit human-approved deletion workflow |
| AIEH-WP1-03 | HIGH | open-agent-builder | Missing resume payload can default to approved | Fail closed; typed signed decision tied to exact pending Action ID |
| AIEH-WP1-04 | HIGH | open-agent-builder | Approval endpoint/Convex mutation accepts caller-supplied userId without resolver binding | Authenticated principal from server identity; enforce owner/approver relationship |
| AIEH-WP1-05 | HIGH | open-agent-builder | Approval history cleanup at 24h and MemorySaver per-instance | Durable append-only Action Ledger and checkpoint persistence |
| AIEH-WP1-06 | HIGH | build-code-harness | CLI input() gate is not scoped GOV-01 approval; test path is interpolated into shell command | HACP approval contract and argv-safe command execution |
| AIEH-WP1-07 | HIGH | rag-sql-router | User-entered SQL reaches DB query path without visible policy boundary | Read-only AST allowlist, bind parameters, row/time limits, tenant isolation |
| AIEH-WP1-08 | HIGH | groundX-doc-pipeline | Uploaded docs flow to hosted provider without documented data classification/retention approval | Data classification, provider approval, residency and delete/retention receipts |
| AIEH-WP1-09 | MEDIUM | groundX-doc-pipeline | Named temporary files created with delete=False; cleanup not demonstrated | Explicit cleanup in finally, secure temp directory, test cleanup paths |
| AIEH-WP1-10 | HIGH | groundX-doc-pipeline | Shared Opik dataset clear/repopulate can erase previous evaluation data | Immutable dataset/run IDs, never clear shared evidence datasets |
| AIEH-WP1-11 | MEDIUM | hugging-face-skills | link-skills.sh runs rm -rf on target skills directory | Canonical path/marker validation, dry-run, confirmation, no broad deletion |
| AIEH-WP1-12 | MEDIUM | hugging-face-skills | GGUF conversion installs build tools and clones/builds external repository without observed immutable upstream pin | Pin upstream commit, image digest, package versions and artifact provenance |
| AIEH-WP1-13 | MEDIUM | trustworthy-rag | Provider trustworthiness score can be mistaken for factual correctness | Calibrate against independent ground truth; score is advisory only |
| AIEH-WP1-14 | MEDIUM | open-agent-builder | Package scripts refer to missing tests/scripts; no local suite found | Restore test contract; define exact reproducible test commands |
| AIEH-WP1-15 | MEDIUM | AIEH repository | Tracked .env contains a fake placeholder key | Ignore .env; scan history before claiming secret closure |

All observations are static source findings. Severity is a triage label, not the result of a penetration test. No exploit demonstration, dependency CVE scan, notebook run, build, or runtime benchmark was performed.

## Recommended HSO reconstruction sequence

1. **Foundation / evidence:** preserve exact source and blob pins; complete license and dependency provenance; make an immutable candidate manifest.
2. **Policy adapters:** define read-only source adapters for graph schemas, skill metadata, retrieval/evaluation records and parser benchmarks.
3. **HACP-bound execution:** any future shell, SQL, remote API, file write or cloud job action must have a bounded Action ID and explicit policy/evidence review.
4. **Negative tests first:** simulate missing approval payload, unbound approver, data deletion, shared-dataset clearing, SQL write statements, invalid file path, token exfiltration, provider refusal and restart loss.
5. **Host acceptance:** no capability advances past candidate/reconstruction state until reproducible tests, independent evaluation and runtime receipts exist.

**WP-1 outcome:** eight candidates decomposed and mapped to HSO ownership at source level. This does not close G2/G3/G4, does not create a verified capability and does not authorize adoption or activation.
