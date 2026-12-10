# Evaluator Team Independent Runner

Separate Preview deployment, client principal, token-signing key and report-signing key.

Runs a deterministic blind first-pass over raw host receipts and exact package/baseline identity, then signs an acceptance report. It will return HOLD when there are only context-dispatch receipts and no semantic execution receipts.

This is a deterministic acceptance runner based on Evaluator Team's stored contract. It is not an LLM Custom Agent and does not claim Notion Custom Agent execution.
