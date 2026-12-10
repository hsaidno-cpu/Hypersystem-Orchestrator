# HSO Founder Skill Runtime Adapter Contract

**Adapter:** `growthforge-founder-skill-methodology-source`  
**Contract:** `HSO-FSK-ADAPTER/1.0.0`  
**Source:** `Jakeschincariol/founder-skill@fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**Parent owner:** `growthforge-business-os`  
**Implementation:** `integrations/founder-skill/adapter.py`  
**State:** `IMPLEMENTED_IN_FEATURE_BRANCH / OCI_PROVIDER_NOT_CONFIGURED / HOST_NOT_ACTIVE`

## 1. Boundary

This is the HSO adapter boundary between the existing GrowthForge business domain, the third-party Founder Skill source and an eventual host/runtime. It does not replace GrowthForge and does not install Claude Code as an HSO runtime.

The contract has a provider-neutral call surface. `SandboxProvider` is the provider interface; `OciSandboxProvider` is the first concrete execution backend. The provider is not configured until an operator supplies a host engine and digest-pinned OCI image. No host process fallback is permitted.

The eleven natural-language skills are routed as child methods to their single GrowthForge owner. Only four allowlisted Python executors are eligible for isolated execution. The other seven skill methods are instruction-routing resources and require a named host integration before they are callable.

## 2. Canonical request

The machine-readable request contract is `contracts/invocation.schema.json`. Each invocation is bound to:

- Action ID and unique run ID;
- one of the eleven source skill IDs and one exact allowlisted executor ID;
- exact upstream repository and pinned source commit;
- explicit number locale and currency where financial inputs apply;
- JSON input payload and deterministic input SHA-256;
- a separate GOV-01 scope-bound approval receipt.

The approval receipt must bind the HSO repository, feature branch, exact HSO head and base SHAs, exact source path/executor, source commit, input/executor scope digest, exact OCI image digest, named execution host, successful CI evidence for that exact head, expiry, nonce and GOV-01 approver. The OCI image and host ID are included in the scope digest; changing either invalidates the approval. A trusted HACP approval verifier must check its signature, freshness, nonce/replay state and exact scope before the provider can run. The adapter does not implement or store HACP signing keys.

The approved `scope_digest` is:

```text
SHA256(canonical_json({
  executor_id,
  source_commit_sha,
  input_sha256,
  runner_image,
  execution_host_id
}))
```

No wildcard executor, arbitrary Python file, path override or caller-supplied shell command is accepted.

## 3. Executor behavior

| Executor ID | Source path | Input/output behavior | Evidence class |
|---|---|---|---|
| `unit-economics` | `skills/founder-cfo/unit_economics.py` | Validate full financial input, explicit currency/locale and cost arrays; return JSON numbers. | `COMPUTED` |
| `consumer-panel` | `skills/founder-consumer/panel.py` | Create one ephemeral run workspace, deal deterministic personas and write briefs. It does not make any buyer respond by itself. | `SIMULATED` |
| `van-westendorp` | `skills/founder-pricing/van_westendorp.py` | Accept at least five normalized, complete, ordered simulated price-response rows; return curve points. | `SIMULATED` |
| `business-plan-compiler` | `skills/founder-plan/compile.py` | Accept a strict file allowlist and normalized financial inputs; write a business-plan draft. Upstream verdict is overwritten and never becomes an HSO readiness state. | `COMPUTED` / compiled artifact |

Real customer/survey/experiment inputs are not admitted by this v1 pricing path. They must enter through a separate HSMART evidence channel with collection provenance, consent/legal basis where required, source digest and independent verification. This deliberate separation prevents synthetic and real observations from sharing an ambiguous bucket.

## 4. Provider and isolation requirements

The current OCI backend enforces:

- image pinned as `name@sha256:<64 lowercase hex>`;
- exact git checkout of the approved upstream source commit;
- container network disabled;
- read-only container root, source mount and input mount;
- ephemeral writable output mount only;
- all Linux capabilities dropped and no-new-privileges enabled;
- CPU, memory, process-count, wall-clock and captured-output limits;
- no secrets passed into the container;
- no dynamic shell, user-selected entrypoint, arbitrary path or arbitrary source file;
- no fallback to local/host Python.

If the host engine, image digest, source pin, approval verifier or approval receipt is absent or invalid, execution fails closed.

## 5. Evidence and read-back

Every completed executor call returns an `HSO-FSK-EXECUTION-RECEIPT/1.0.0` envelope containing Action ID, run ID, executor ID, exact source commit, input/output digests, evidence class, sandbox controls and the independent-verification/host-acceptance states.

The caller must append the receipt to the HACP Action Ledger/Event Manager, read back the target artifact from its final host location, and request independent evaluation. The current adapter library does not itself connect to HACP or write a durable central ledger; these are explicit host-integration acceptance requirements, not claimed behavior.

A returned receipt means the isolated executor returned a result. It does not mean the result was independently verified, a customer claim was validated, or a production workflow succeeded.

## 6. GrowthForge routing

All eleven capabilities route through `growthforge-orchestrator` to one existing primary owner:

- Business strategy: Founder Board and Founder Plan.
- Market/customer intelligence: Founder Competitors and Founder Consumer.
- Product/offer innovation: Founder Pricing and Founder Offer.
- Financial modeling/unit economics: Founder CFO.
- Marketing campaigns: Founder Marketing and Founder Launch.
- Brand positioning: Founder Brand.
- Operations automation: Founder Ops.

Supporting skills are listed in `docs/OWNERSHIP-MAPPING.md`. No new top-level Business OS, plugin owner or parallel router is created. The router chooses the smallest useful skill set and uses explicit artifact handoffs.

## 7. Projection and evidence semantics

The adapter never emits an upstream `Profitable` verdict as a trusted outcome.

- Missing CFO or panel output: `INCOMPLETE_INPUTS`.
- Failed financial or simulated threshold checks: `PROJECTED_ECONOMICS_FAIL`.
- Passing calculations and simulated panel threshold: `PROJECTED_ECONOMICS_PASS`.
- Every projected result retains `REAL_MARKET_VALIDATION_PENDING`.
- Synthetic panel outputs always retain `SIMULATED` and `real_customer_count = 0`.

A projected pass is not proof of profitability, demand, cash collection, market fit, or operational viability.

## 8. Interface status

| Surface | State |
|---|---|
| Python adapter library | IMPLEMENTED IN FEATURE BRANCH |
| Provider-neutral provider interface | IMPLEMENTED |
| OCI execution backend | IMPLEMENTED; requires engine, immutable image digest and exact source checkout |
| HACP approval-verifier integration | NOT_CONNECTED |
| HACP Action Ledger/Event Manager write | NOT_CONNECTED |
| HSO CLI | NOT_IMPLEMENTED |
| MCP server/tools | NOT_IMPLEMENTED |
| HTTP API | NOT_IMPLEMENTED |
| Eleven-skill host indexing | NOT_CONFIGURED |
| Host-native invocation | NOT_RUN |
| Target artifact read-back at a named host | NOT_RUN |
| Independent acceptance | NOT_RUN |
| Production readiness | NOT_CLAIMED |

## 9. Activation gate

Runtime activation remains blocked until the operator identifies the exact host/environment and runner image digest, the HACP approval verifier and durable receipt write-back are connected, exact-head CI passes, the host indexes the intended capabilities, negative tests pass, a host-native call produces a read-back artifact, and an independent evaluator accepts the receipt. Any production activation requires a separate GOV-01 approval bound to the exact Action ID, target, branch/head/base SHA, scope digest, CI evidence, expiry and nonce.
