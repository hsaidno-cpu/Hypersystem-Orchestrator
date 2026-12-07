# HSO Open Vetta Skills Adapter

**Version:** 0.1.0  
**Type:** Skills-only Vetta marketplace adapter  
**Host target:** Open Vetta Desktop 0.6.42  
**Host activation:** NOT_RUN

The adapter exposes three HSO-authored skills:

- `hso-ecosystem-audit`
- `hso-bounded-engineering`
- `hso-evidence-assurance`

It contains Markdown instructions and metadata only. It does not include a plugin, MCP server, executable, shell installer, credentials or automatic actions. Skills are advisory instructions, not a security sandbox or authorization engine.

Source of truth: `.vetta/marketplace.source.json`. The preview distribution is isolated on branch `vetta-preview-20261207` at `.vetta/marketplace.json`. It is not the published `gh-pages` channel.

Static validation is performed by:

```bash
python tools/validate_vetta_adapter.py
python -m unittest tests.test_vetta_adapter -v
```

Host discovery, installation, invocation, negative tests and rollback remain NOT_RUN until a named Vetta Desktop host is exercised and a receipt is captured. See [HOST-ACTIVATION.md](HOST-ACTIVATION.md).
