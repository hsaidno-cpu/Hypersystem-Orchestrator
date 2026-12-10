# ADR — HSO FLOSS Browser Automation Bridge

- **Status:** PROPOSED / DESIGN SELECTED / IMPLEMENTATION NOT STARTED
- **Decision date:** 2 December 2026
- **Decision owner:** GOV-01
- **Tracking issue:** [#82](https://github.com/hsaidno-cpu/Hypersystem-Orchestrator/issues/82)
- **Target component identity:** `hso-browser-automation-bridge`
- **Supersedes:** TinyFish as a browser-automation runtime dependency *inside HSO only*

## 1. Decision

Adopt a HSO-operated, FLOSS-first browser automation stack:

1. **Browser Use OSS 1.0.9 (MIT)** as the primary natural-language browser-agent library.
2. **Playwright 1.65.2 (Apache-2.0)** as the deterministic browser automation and test substrate.
3. **HSO-owned Browser Automation MCP/API adapter** as the only browser-control interface exposed to HSO agents and HACP.
4. **Self-managed Chromium** running in an isolated worker container.
5. **HSO Browser Profile Manager** for encrypted, scoped, revocable and expiring authenticated browser sessions.

Do not use Browser Use Cloud, Browser Use hosted agent API, Browser Use proxy/stealth/CAPTCHA products, or any TinyFish runtime endpoint in the HSO FLOSS baseline. The browser agent must be runnable on OCI and on another generic cloud/VPS provider without changing HACP Action identity or approval semantics.

This ADR does **not** remove or disable the TinyFish connector from the ChatGPT product environment. It replaces TinyFish as an HSO runtime dependency. The ChatGPT connector is platform-level and is outside this repository's control.

## 2. Why this stack

### Browser Use — agent layer

The Browser Use project publishes a Python library under the MIT license. The project describes its open-source agent as writing Python against a persistent REPL and Chrome DevTools Protocol (CDP), and supports local browser execution and user-selected LLM providers. The project also offers proprietary hosted products; those products are explicitly excluded.

Pin the Python distribution to exactly:

```text
browser-use==1.0.9
```

The 1.0.9 release was published on 26 November 2026 with PyPI provenance pointing to the official `browser-use/browser-use` repository and commit `717694f63b61319cb20fe0359378e07aaa2baa2d`. Do not use a floating `>=` version or an unreviewed prerelease.

### Playwright — deterministic execution layer

Use Playwright under Apache-2.0 for deterministic page inspection, navigation, locators, screenshots, downloads, and fixture acceptance. Pin exactly `playwright==1.65.2` together with its matching browser build. This stable release was published by the official Playwright project on 1 December 2026; do not use the 1.66.0 alpha line in production.

Do not adopt the current `@playwright/mcp` package as the baseline without a separate compatibility review: its package metadata currently pins a Playwright prerelease build. HSO should own a narrow MCP/API adapter implemented against a stable Playwright release. That avoids making an upstream prerelease MCP package a core runtime dependency.

### Chromium — browser runtime

Run Chromium headlessly in the HSO worker container. The container must be non-root and retain the browser sandbox. Use a separate OS identity, seccomp restrictions, and no Docker socket. The same worker image must build for `linux/arm64` and `linux/amd64`.

## 3. Component boundaries

```text
GOV-01
  |
  v
HSO HACP — Action identity, policy, grants, approvals, audit and verification
  |
  +--> HSO Browser Task Adapter (MCP/API)
          |
          +--> Browser Use Agent (MIT)
          |       |
          |       +--> LLM Provider Adapter (optional external or local)
          |
          +--> Playwright Deterministic Adapter (Apache-2.0)
          |
          +--> Browser Profile Manager
          |       |
          |       +--> encrypted per-user / per-site profile storage
          |
          +--> Isolated Chromium Worker
                  |
                  +--> allowed target website(s)
```

**HACP is authoritative.** Browser Use cannot create or approve its own grants, change HACP state, broaden a target scope, or declare a consequential action authorized. Agent output and page contents are untrusted data.

The Browser Task Adapter must be provider-neutral. OCI-specific deployment resources live in the OCI infrastructure module; the worker and profile contracts remain portable.

## 4. Task execution contract

Each browser job must carry:

- HACP `action_id` and immutable action revision;
- exact allowed origin/host and path scope;
- operation allowlist (for example navigate, inspect, click, type, screenshot, download);
- profile/session reference, not raw cookies or credentials;
- one-time grant ID, nonce and expiry;
- time, CPU, memory, page-count and download-size ceilings;
- evidence destination and redaction policy.

The worker must validate the grant before every state-changing browser action, not merely once at session startup. A changed URL/host, expired grant, unexpected redirect, scope mismatch, stale Action revision, or policy failure must stop execution and return a structured denial to HACP.

Only one controller may own a browser session at a time. Browser Use and Playwright must not race against the same page concurrently. A deterministic handoff must close or release the current controller before another controller acts.

## 5. Authentication and browser profiles

- Maintain separate browser contexts/profiles per user, tenant and target service.
- Profile data includes cookies, local storage, IndexedDB and authentication state; treat it as a secret.
- Encrypt profiles at rest with HSO-managed envelope encryption; keep encryption keys outside browser containers and outside Git.
- Use short-lived profile leases and explicit revocation; destroy ephemeral contexts after each job.
- Never send raw cookies, bearer tokens, passwords, OTPs, private keys or API credentials into an LLM prompt, trace, task result or log.
- Human login, MFA, CAPTCHA and identity verification must be completed by the user through a controlled handoff. The FLOSS baseline does not solve or bypass CAPTCHA, MFA or anti-bot controls.
- Respect website terms, robots/automation restrictions, rate limits and user authorization.

## 6. Security model

Browser workers process hostile web content. Treat all page text, DOM content, downloads, links, screenshots and attachments as untrusted input.

Required controls:

1. Non-root browser process, Chromium sandbox and seccomp. The Playwright Docker guidance recommends a separate user and seccomp profile for untrusted web content.
2. No privileged host mounts, Docker socket, cloud-init data, instance identity credentials, OCI API keys or HACP signing secrets in the worker.
3. Egress allowlist, DNS controls and protection against SSRF, localhost/private-network access and cloud metadata endpoints. Revalidate every redirect and resolved destination IP.
4. File download path sandbox, content-size ceiling, MIME/type checks, malware scanning where available and no automatic execution of downloaded files.
5. Per-job CPU, memory, PID, page-count, wall-time and output-size limits.
6. Redact sensitive page data from screenshots, traces, artifacts and logs where feasible.
7. Prompt-injection tests: hostile page content must not override HACP policy, tool allowlists, system instructions or authorization.
8. Explicit human approval for purchase/payment, account creation, external publication, message/email sending, deletion, permission changes, legal/financial form submission and any irreversible action.
9. Append-only evidence of action grant, requested operation, target URL, observed result, screenshot/trace digest, exit status and verifier result.
10. Worker kill switch and immediate profile lease revocation.

## 7. OCI pilot resource limits

Initial proposed ceilings for the 2-OCPU / 12-GB A1 pilot:

| Limit | Initial cap |
| --- | ---: |
| Browser worker replicas | 1 |
| Active browser sessions | 1 |
| Pages/tabs per session | 5 |
| Browser worker memory | 2 GiB |
| Browser worker CPU | 1 vCPU quota |
| Worker PID limit | 512 |
| Default task deadline | 10 minutes |
| Maximum policy override | 15 minutes |
| Download size | 25 MiB per job (proposal) |
| Browser agent local LLM | Disabled on OCI pilot |

These are initial engineering ceilings, not measured safe limits. Benchmark them on the actual A1 host before acceptance. Keep the HACP API, PostgreSQL, monitoring and recovery reserve separate from the browser worker. Queue work rather than raising concurrency beyond the cap.

## 8. Provider and model independence

- Browser Use OSS must be invoked through an HSO-owned adapter.
- Do not require Browser Use Cloud API keys or any hosted browser service.
- LLM selection remains under the HSO AI provider adapter. A remote API may be used as an optional provider, but browser execution and HACP state must not depend on it.
- A local model may be evaluated on a larger future host. The OCI 2-OCPU/12-GB pilot is not sized for useful local LLM inference.
- Keep model code, weights, training-data information and usage terms as separate HSAR license metadata; MIT for Browser Use does not make an external model FLOSS.
- Preserve standard PostgreSQL and provider-neutral object/profile storage interfaces so the worker can move from OCI to any compatible VPS.

## 9. License and provenance baseline

| Component | Selected line | License | Verification |
| --- | --- | --- | --- |
| Browser Use | 1.0.9 | MIT | PyPI release and provenance |
| Playwright | 1.65.2 | Apache-2.0 | Official release v1.65.2, 1 Dec 2026 |
| HSO adapter | To be implemented | HSO-selected FLOSS license | Own source and SBOM |
| Chromium | Exact distro/browser build to be pinned | BSD-style and third-party notices | Upstream Chromium notices |
| Model provider | Optional | Separate per-model review | HSAR model license record |

Before release, generate an SBOM, lock the full transitive dependency set, scan licenses/vulnerabilities, record checksums/provenance and retain all required third-party notices. FLOSS status of the agent libraries is not proof that every transitive dependency or selected model is FLOSS.

## 10. Alternatives considered

| Option | Disposition | Reason |
| --- | --- | --- |
| TinyFish hosted browser agent | Reject as HSO runtime dependency | External hosted service, non-FLOSS runtime and separate usage wallet |
| Browser Use Cloud | Reject for FLOSS baseline | Hosted agent/browser, proxy, stealth and CAPTCHA features are proprietary services |
| Browser Use OSS alone | Keep as agent layer | Best current FLOSS high-level browser-agent candidate; needs bounded deterministic adapter and isolated browser host |
| Playwright alone | Keep as execution layer | Excellent deterministic automation but not a complete autonomous reasoning agent |
| Official Playwright MCP | Do not pin as baseline yet | Current package metadata pins a Playwright prerelease; build HSO-owned MCP adapter against stable Playwright |
| Stagehand | Alternative, not selected | MIT-licensed, but not required for the initial Browser Use + Playwright architecture |

## 11. Acceptance gates

- [ ] Pin Browser Use 1.0.9 and exact transitive dependencies; capture SBOM and license notices.
- [ ] Pin a stable Playwright version and matching browser image.
- [ ] Build and smoke-test the worker on ARM64 and AMD64.
- [ ] Prove Browser Use connects to self-managed Chromium without Browser Use Cloud credentials or network calls.
- [ ] Verify HSO MCP/API methods and per-action grant validation.
- [ ] Verify browser session ownership prevents Browser Use/Playwright races.
- [ ] Verify profile encryption, per-user/site isolation, expiry, revocation and worker restart recovery.
- [ ] Run prompt-injection, SSRF, redirect, metadata-service, local-network, malicious download and path traversal tests.
- [ ] Verify worker CPU/RAM/PID/time/page/download ceilings.
- [ ] Verify sensitive material never appears in prompts, logs, traces or evidence artifacts.
- [ ] Verify approval gates block send, submit, publish, payment, account creation, deletion and permission changes.
- [ ] Run owned-site acceptance against the actual OCI A1 pilot.
- [ ] Prove migration to a generic AMD64 VPS without changing HACP Action IDs, state or approval contracts.

## 12. Rollout and governance boundary

Phases:

1. **ADR and license gate** — this document and issue #82.
2. **Independent component repository** — implementation, tests, SBOM and pinned provenance.
3. **Local isolated PoC** — owned test sites only; no production credentials.
4. **Cloud pilot integration** — only after OCI account/quota/capacity and cloud pilot authorization are ready.
5. **Security and 24/7 acceptance** — restart/recovery, profile security, prompt-injection, SSRF, portability, cost limits.
6. **HSAR registration** — only after exact source, license, tests and invocation evidence exist.

This ADR authorizes architecture selection and design work only. It does not create cloud resources, credentials, browser profiles, external service accounts, deployments or autonomy expansion. Consequential browser actions remain under HACP and GOV-01 policy.

## References

- https://github.com/browser-use/browser-use
- https://pypi.org/project/browser-use/
- https://github.com/microsoft/playwright
- https://playwright.dev/docs/docker
- https://github.com/microsoft/playwright-mcp
- https://github.com/browserbase/stagehand

**Disposition:** FLOSS STACK SELECTED FOR HSO DESIGN / IMPLEMENTATION PENDING / NOT DEPLOYED / TINYFISH CHATGPT CONNECTOR UNCHANGED.
