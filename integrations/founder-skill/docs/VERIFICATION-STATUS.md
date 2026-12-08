# Founder Skill — Verification Status

**Pinned source:** `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d`  
**Observed source inventory:** 30 file blobs / 44 tree entries  
**Upstream test modules present:** 5  
**HSO adapter execution:** NOT_RUN  
**Host indexing:** NOT_CONFIGURED  
**Callability:** NOT_CONFIGURED  
**Live invocation:** NOT_RUN  
**Independent acceptance:** NOT_RUN  
**Production readiness:** NOT_CLAIMED

## Evidence distinction

- Repository metadata, manifest, LICENSE and recursive tree were inspected statically.
- Upstream test-file presence is not a test result.
- Open upstream PR descriptions report their own test claims; none is accepted as HSO evidence.
- No Python test suite has been executed in this HSO task environment.
- No host, CLI adapter, MCP server, HTTP API or runtime workflow has been invoked.
- No real customer, survey, preorder, paid pilot or market outcome was observed.

## Known upstream findings

- Issue #1: https://github.com/Jakeschincariol/founder-skill/issues/1
- Issue #20: https://github.com/Jakeschincariol/founder-skill/issues/20
- PR #13: https://github.com/Jakeschincariol/founder-skill/pull/13 (open)
- PR #16: https://github.com/Jakeschincariol/founder-skill/pull/16 (open)
- PR #18: https://github.com/Jakeschincariol/founder-skill/pull/18 (open)

## Required HSO acceptance sequence

1. Re-run upstream tests against the pinned commit in an isolated Python 3.8+ environment.
2. Independently reproduce/test reported defects; add regression and negative tests.
3. Add untrusted-source/prompt-injection tests for competitor reviews and web material.
4. Validate financial input completeness, finite values, currency/locale parsing and independent golden outputs.
5. Validate consumer-panel run isolation, pitch identity, seed reuse, invalid-answer rejection and explicit simulated evidence.
6. Validate compiler behavior for missing, malformed, stale and insufficient data; no positive readiness verdict when required evidence is missing.
7. Test the HSO adapter on a named host, capture host-native invocation and target read-back, and obtain independent evaluator acceptance.
