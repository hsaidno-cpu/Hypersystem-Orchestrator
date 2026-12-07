# REA Defense Superhead — Registration Checklist

Status: **PROPOSED_REGISTRATION**. Keep all catalog state unchanged until the gates below are evidenced.

## Source and identity

- [ ] Create a dedicated canonical child repository under the HSO one-plugin/one-repository architecture.
- [ ] Transfer the reviewed TypeScript package, tests, CI, docs, Agent Skill, slash command, and manifest into that repository.
- [ ] Pin the exact source commit and record repository visibility, license, owner, package version, and provenance.
- [ ] Create/assign a real Plugin Creator identity/release only if the product will be published through that platform. Never fabricate IDs.
- [ ] Compare the canonical Git source against the installed package, file by file, and record parity/drift.

## HSO / HSAR integration

- [ ] Add a new catalog identity only after its source and platform fields are authoritative.
- [ ] Add a matching instruction-snapshot index record and reconcile total plugin/skill counts.
- [ ] Add positive/negative routing triggers and explicit boundaries against A.S.F.R.E.E, SKILL ANALYZER, Evaluator Team, SDO, and Plugin Agent Orchestrator.
- [ ] Add the compatibility/handoff contract and validate it with the HSO catalog and schema test suite.
- [ ] Confirm license and distribution eligibility; private-source restrictions remain in force until rights are cleared.

## Runtime and release evidence

- [ ] Run `npm install`, `npm run check`, and CI using the official dependency graph.
- [ ] Exercise the MCP server with MCP Inspector and at least one intended coding-agent host.
- [ ] Confirm `REA_SHIELD_ROOT` confinement and local resource limits on each target host.
- [ ] Run target-application smoke, integration, startup, and critical-user-workflow tests after any separately implemented build changes.
- [ ] Verify integrity baseline and, where configured, the Ed25519 signature.
- [ ] Record exact commit, CI run, MCP host/version, invocation receipt, and verification evidence.

## Governance

- [ ] Request GOV-01 disposition against the exact PR head SHA and evidence set.
- [ ] Do not merge, deploy, publish, enable credentials, or increase autonomy before the required approval.
