# Claude-Red Defensive Conversion Map

- Upstream repository: https://github.com/SnailSploit/Claude-Red
- Pinned commit: `6196ba7464662de34e8744d359f175d1a7bca530`
- Upstream inventory at pinned commit: 79 SKILL.md files across 23 categories.
- HSO release: HSO Sentinel 0.2.0.
- Import policy: external source is read-only and untrusted; no upstream skill body is redistributed by this plugin.
- Rights: root MIT license identified; per-file third-party source/attribution clearance remains a WP-01 obligation.

## Implemented HSO defensive reconstructions

| Upstream skill | HSO skill | Upstream Git blob |
|---|---|---|
| `offensive-ai-security` | `ai-security-assurance` | `0311833b25f47da1c9ec6cf8643612941a2e562b` |
| `offensive-supply-chain` | `supply-chain-assurance` | `ecf5873a84c3221a5a813f70b898a7859c58555a` |
| `offensive-cicd-pipeline` | `cicd-pipeline-assurance` | `b3cbe34e94405efcc018bc8c9af19a2c8f11dfc0` |
| `offensive-api-security` | `api-security-assurance` | `b8dbb433bc509f790c209bf78e6cb01f17466f37` |
| `offensive-api-abuse` | `api-abuse-assurance` | `8b7aa8d67a5be2d46b7c31e35f98be31a747a284` |
| `offensive-cloud` | `cloud-security-assurance` | `2d374ac19bb2032d9720c21e309c6b6dfd79d8c4` |
| `offensive-reporting` | `security-evidence-reporting` | `536c2dd0d422b0925bfe34ca834f03e47dca7e76` |
| `offensive-bug-identification` | `vulnerability-research-assurance` | `6334f88fe036f0ac7d9be935c8f44e261fd63679` |
| `offensive-fuzzing` | `fuzzing-assurance` | `b66cdaec4043e4be08a28774ac328fff8eebdb82` |

## Remaining source candidates

The remaining upstream skill files remain external source candidates, not imported HSO capabilities. They must be inventoried and transformed under the same protocol:
1. pin the exact source file and blob;
2. document author, origin, third-party references, license and permission evidence;
3. decompose technique into preconditions, threat objective, observable signals and affected assets;
4. invert into defensive assurance, detection, resilience or safe sandbox validation;
5. author an HSO-original capability skill with inputs, workflow, outputs, limitations and test requirements;
6. independently evaluate the new skill and update the evidence-bound capability graph.

## High-risk domains

EDR evasion, keylogging, persistence, data exfiltration, C2, anti-forensics, shellcode, phishing and advanced red-team content must be transformed into detection assurance, endpoint hardening, DLP/egress testing, audit integrity, awareness testing or isolated robustness work. They must not become unrestricted autonomous execution instructions.
