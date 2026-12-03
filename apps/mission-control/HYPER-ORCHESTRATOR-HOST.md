HSO Mission Control Hyper-Orchestrator Host Bridge

GET /api/hyper-orchestrator/index performs scoped OAuth index discovery, MCP handshake, exact two-tool discovery, six-skill inventory validation and RS256 receipt verification.

POST /api/hyper-orchestrator/invoke performs scoped OAuth dispatch for one allowlisted skill and verifies its RS256 host receipt, package identity, target SHA and skill context digest.

Both endpoints require a Supabase-authenticated user with an active hso_members row. The pinned baseline is 967928441163fdc1d8028d2b53fc0d144e188b5a. The endpoint intentionally reports DISPATCHED, not COMPLETED: semantic/model reasoning still requires a caller runtime.
