# HSO Hyper-Orchestrator Authenticated Host

- Plugin: plugins_6b10e9ce438c8191a12adcb7f25c20a6
- Release: pluginrel_6b10e9d1908481918a1d90a0e7c11c99
- Version: 0.1.0
- Package archive SHA-256: 68b1effe0da915f5f4d560565d4ffb3bb2282f65992dbe2f0835d8d6cac633bd
- Accepted evidence target SHA: 967928441163fdc1d8028d2b53fc0d144e188b5a

Provides OAuth2 client-credentials auth, an MCP JSON-RPC endpoint, six exact skill documents, runtime SHA-256 indexing and RS256 signed host receipts.

Execution boundary: this service performs authenticated host-native skill-context dispatch. It returns exact skill instructions to the authenticated caller. It does not itself perform model reasoning or claim semantic completion; receipts record this boundary.
