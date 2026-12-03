import { createHash, createPublicKey, randomUUID, verify } from "node:crypto";

const EXPECTED = {
  targetSha: "967928441163fdc1d8028d2b53fc0d144e188b5a",
  pluginId: "plugins_6b10e9ce438c8191a12adcb7f25c20a6",
  releaseId: "pluginrel_6b10e9d1908481918a1d90a0e7c11c99",
  version: "0.1.0",
  packageSha256: "68b1effe0da915f5f4d560565d4ffb3bb2282f65992dbe2f0835d8d6cac633bd",
  hostId: "hso-hyper-orchestrator-host",
  issuer: "urn:hso:hyper-orchestrator-host:v1",
  audience: "urn:hso:hyper-orchestrator:mcp:v1",
  principal: "hso-hyper-orchestrator-runtime",
  receiptKid: "hso-host-receipt-20261203",
  protocol: "2025-03-26",
} as const;

export const HYPER_SKILL_IDS = [
  "hyper-orchestrator",
  "recursive-atomic-decomposition",
  "adversarial-root-cause-intelligence",
  "evidence-9e-assurance",
  "hsar-specialist-routing",
  "trilogy-comparative-synthesis",
] as const;
export type HyperSkillId = (typeof HYPER_SKILL_IDS)[number];

type HostConfig = {
  mcpUrl: string; tokenUrl: string; clientId: string; clientSecret: string;
  audience: string; issuer: string; expectedSubject: string; receiptPublicKey: string;
  baselineSha: string; pluginId: string; releaseId: string; version: string; packageSha256: string;
};
type JwsReceipt = { jws: string; payload?: Record<string, unknown> };

export class HyperHostError extends Error {
  status: number; code: string;
  constructor(message: string, status = 502, code = "hyper_host_error") {
    super(message); this.name = "HyperHostError"; this.status = status; this.code = code;
  }
}
const sha256 = (value: string) => createHash("sha256").update(value, "utf8").digest("hex");

function requiredEnv(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) throw new HyperHostError("Missing required Preview configuration: " + name, 503, "host_not_configured");
  return value;
}
function safeHttpsUrl(value: string, name: string, expectedPath: string): string {
  let url: URL;
  try { url = new URL(value); } catch { throw new HyperHostError(name + " is not a valid URL", 503, "host_config_invalid"); }
  if (url.protocol !== "https:" || url.username || url.password || url.search || url.hash || (url.port && url.port !== "443")) {
    throw new HyperHostError(name + " must be a public HTTPS URL without credentials, query or fragment", 503, "host_config_invalid");
  }
  if (url.pathname.replace(/\/+$/, "") !== expectedPath) throw new HyperHostError(name + " must end with " + expectedPath, 503, "host_config_invalid");
  return url.toString().replace(/\/+$/, "");
}
function getConfig(): HostConfig {
  const config: HostConfig = {
    mcpUrl: safeHttpsUrl(requiredEnv("HSO_HYPER_MCP_SERVER_URL"), "HSO_HYPER_MCP_SERVER_URL", "/api/mcp"),
    tokenUrl: safeHttpsUrl(requiredEnv("HSO_HYPER_OIDC_TOKEN_URL"), "HSO_HYPER_OIDC_TOKEN_URL", "/api/oauth/token"),
    clientId: requiredEnv("HSO_HYPER_OIDC_CLIENT_ID"),
    clientSecret: requiredEnv("HSO_HYPER_OIDC_CLIENT_SECRET"),
    audience: requiredEnv("HSO_HYPER_OIDC_AUDIENCE"),
    issuer: requiredEnv("HSO_HYPER_OIDC_ISSUER"),
    expectedSubject: requiredEnv("HSO_HYPER_OIDC_EXPECTED_SUBJECT"),
    receiptPublicKey: requiredEnv("HSO_HYPER_RECEIPT_PUBLIC_KEY"),
    baselineSha: requiredEnv("HSO_HYPER_BASELINE_SHA"),
    pluginId: requiredEnv("HSO_HYPER_PLUGIN_ID"),
    releaseId: requiredEnv("HSO_HYPER_RELEASE_ID"),
    version: requiredEnv("HSO_HYPER_PLUGIN_VERSION"),
    packageSha256: requiredEnv("HSO_HYPER_PACKAGE_SHA256"),
  };
  const pins: Array<[keyof HostConfig, string]> = [
    ["baselineSha", EXPECTED.targetSha], ["pluginId", EXPECTED.pluginId],
    ["releaseId", EXPECTED.releaseId], ["version", EXPECTED.version],
    ["packageSha256", EXPECTED.packageSha256], ["audience", EXPECTED.audience],
    ["issuer", EXPECTED.issuer], ["expectedSubject", EXPECTED.principal],
  ];
  for (const [key, expected] of pins) {
    if (config[key] !== expected) throw new HyperHostError("Preview configuration drift detected for " + key, 503, "host_config_drift");
  }
  return config;
}

async function fetchJson(url: string, init: RequestInit, label: string) {
  let response: Response;
  try {
    response = await fetch(url, { ...init, cache: "no-store", redirect: "manual", signal: AbortSignal.timeout(20_000) });
  } catch {
    throw new HyperHostError(label + " endpoint is unreachable", 502, "host_unreachable");
  }
  if (response.status >= 300 && response.status < 400) throw new HyperHostError(label + " endpoint returned an unexpected redirect", 502, "host_redirect_rejected");
  const text = await response.text();
  let body: Record<string, any>;
  try { body = text ? JSON.parse(text) : {}; }
  catch { throw new HyperHostError(label + " endpoint returned non-JSON content (HTTP " + response.status + ")", 502, "host_invalid_response"); }
  if (!response.ok) {
    const status = response.status === 401 || response.status === 403 ? 502 : response.status >= 500 ? 503 : 502;
    throw new HyperHostError(label + " rejected the request (HTTP " + response.status + ")", status, "host_request_rejected");
  }
  return { body, response };
}

async function obtainAccessToken(config: HostConfig, scope: "hyper:index" | "hyper:invoke"): Promise<string> {
  const form = new URLSearchParams({
    grant_type: "client_credentials", client_id: config.clientId, client_secret: config.clientSecret,
    audience: config.audience, scope,
  });
  const { body } = await fetchJson(config.tokenUrl, {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded", accept: "application/json" },
    body: form.toString(),
  }, "Hyper-Orchestrator OAuth");
  if (typeof body.access_token !== "string" || body.token_type !== "Bearer" || body.scope !== scope ||
      typeof body.expires_in !== "number" || body.expires_in < 30) {
    throw new HyperHostError("OAuth response did not grant the exact required scope", 502, "host_oauth_contract_mismatch");
  }
  return body.access_token;
}

type McpContext = { config: HostConfig; sessionId: string; headers: HeadersInit };

async function openMcpSession(scope: "hyper:index" | "hyper:invoke"): Promise<McpContext> {
  const config = getConfig();
  const token = await obtainAccessToken(config, scope);
  const baseHeaders = {
    authorization: "Bearer " + token,
    "content-type": "application/json",
    accept: "application/json, text/event-stream",
    "MCP-Protocol-Version": EXPECTED.protocol,
  };
  const { body: initialized, response } = await fetchJson(config.mcpUrl, {
    method: "POST", headers: baseHeaders,
    body: JSON.stringify({
      jsonrpc: "2.0", id: "hso-init-" + randomUUID(), method: "initialize",
      params: { protocolVersion: EXPECTED.protocol, capabilities: {}, clientInfo: { name: "hso-mission-control", version: "0.1.0" } },
    }),
  }, "Hyper-Orchestrator MCP initialize");
  if (initialized.result?.protocolVersion !== EXPECTED.protocol) throw new HyperHostError("MCP protocol version negotiation failed", 502, "mcp_protocol_mismatch");
  const sessionId = response.headers.get("mcp-session-id");
  if (!sessionId) throw new HyperHostError("MCP host did not return a session ID", 502, "mcp_session_missing");
  const headers = { ...baseHeaders, "Mcp-Session-Id": sessionId };
  const notification = await fetch(config.mcpUrl, {
    method: "POST", headers, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }),
    cache: "no-store", redirect: "manual", signal: AbortSignal.timeout(20_000),
  });
  if (notification.status !== 202) throw new HyperHostError("MCP initialized notification was not acknowledged", 502, "mcp_initialization_failed");
  const listed = await fetchJson(config.mcpUrl, {
    method: "POST", headers,
    body: JSON.stringify({ jsonrpc: "2.0", id: "hso-tools-" + randomUUID(), method: "tools/list", params: {} }),
  }, "Hyper-Orchestrator tools/list");
  const tools = listed.body.result?.tools;
  const names = Array.isArray(tools) ? tools.map((tool: any) => tool?.name).sort() : [];
  const expected = ["hyper_host_index_status", "invoke_hyper_skill"].sort();
  if (JSON.stringify(names) !== JSON.stringify(expected)) throw new HyperHostError("MCP tool discovery differs from the pinned two-tool contract", 502, "mcp_tool_contract_mismatch");
  return { config, sessionId, headers };
}
async function callTool(context: McpContext, name: string, args: Record<string, unknown>, requestId: string) {
  const { body } = await fetchJson(context.config.mcpUrl, {
    method: "POST", headers: context.headers,
    body: JSON.stringify({ jsonrpc: "2.0", id: requestId, method: "tools/call", params: { name, arguments: args } }),
  }, "Hyper-Orchestrator " + name);
  if (body.error) throw new HyperHostError("Hyper-Orchestrator MCP returned a JSON-RPC error", 502, "mcp_tool_call_failed");
  const result = body.result;
  const data = result?.structuredContent ?? (typeof result?.content?.[0]?.text === "string" ? parseTextPayload(result.content[0].text) : null);
  if (!data || typeof data !== "object") throw new HyperHostError("MCP tool returned no structured result", 502, "mcp_result_missing");
  return data as Record<string, any>;
}
function parseTextPayload(text: string): Record<string, unknown> | null {
  try { const value = JSON.parse(text); return value && typeof value === "object" && !Array.isArray(value) ? value : null; }
  catch { return null; }
}
function verifyHostReceipt(receipt: JwsReceipt, context: McpContext, expected: Record<string, unknown>) {
  if (!receipt || typeof receipt.jws !== "string") throw new HyperHostError("Host response omitted its signed receipt", 502, "host_receipt_missing");
  const parts = receipt.jws.split(".");
  if (parts.length !== 3) throw new HyperHostError("Host receipt is not a compact JWS", 502, "host_receipt_malformed");
  let header: Record<string, any>, payload: Record<string, any>;
  try {
    header = JSON.parse(Buffer.from(parts[0], "base64url").toString("utf8"));
    payload = JSON.parse(Buffer.from(parts[1], "base64url").toString("utf8"));
  } catch { throw new HyperHostError("Host receipt JWS could not be decoded", 502, "host_receipt_malformed"); }
  if (header.alg !== "RS256" || header.kid !== EXPECTED.receiptKid) throw new HyperHostError("Host receipt algorithm or key ID is not pinned", 502, "host_receipt_key_mismatch");
  let valid = false;
  try { valid = verify("RSA-SHA256", Buffer.from(parts[0] + "." + parts[1]), createPublicKey(context.config.receiptPublicKey), Buffer.from(parts[2], "base64url")); }
  catch { valid = false; }
  if (!valid) throw new HyperHostError("Host receipt RS256 signature is invalid", 502, "host_receipt_signature_invalid");
  if (receipt.payload && JSON.stringify(receipt.payload) !== JSON.stringify(payload)) throw new HyperHostError("Receipt payload differs from signed JWS payload", 502, "host_receipt_payload_mismatch");
  const required: Record<string, unknown> = {
    issuer: EXPECTED.issuer, host_id: EXPECTED.hostId, reviewer_principal: EXPECTED.principal,
    session_id: context.sessionId, target_sha: context.config.baselineSha,
    plugin_id: context.config.pluginId, release_id: context.config.releaseId,
    plugin_version: context.config.version, package_sha256: context.config.packageSha256,
    authority_scope: "HSAR_DELEGATED_P0_READ_ONLY", ...expected,
  };
  for (const [key, value] of Object.entries(required)) {
    if (payload[key] !== value) throw new HyperHostError("Signed host receipt is not bound to expected " + key, 502, "host_receipt_binding_failed");
  }
  const issued = Date.parse(payload.issued_at);
  if (!Number.isFinite(issued) || Math.abs(Date.now() - issued) > 5 * 60 * 1000) throw new HyperHostError("Host receipt is outside the five-minute acceptance window", 502, "host_receipt_stale");
  return payload;
}

export async function fetchHyperHostIndex() {
  const context = await openMcpSession("hyper:index");
  const requestId = "hso-index-" + randomUUID();
  const args = { target_sha: context.config.baselineSha };
  const data = await callTool(context, "hyper_host_index_status", args, requestId);
  if (data.status !== "INDEXED" || data.skill_count !== HYPER_SKILL_IDS.length ||
      data.baseline_sha !== context.config.baselineSha || data.plugin_id !== context.config.pluginId ||
      data.release_id !== context.config.releaseId || data.version !== context.config.version ||
      data.package_sha256 !== context.config.packageSha256 || !Array.isArray(data.skills) ||
      data.skills.length !== HYPER_SKILL_IDS.length) {
    throw new HyperHostError("Host index identity or six-skill inventory does not match the pinned package", 502, "host_index_contract_mismatch");
  }
  const ids = data.skills.map((skill: any) => skill.skill_id).sort();
  if (JSON.stringify(ids) !== JSON.stringify([...HYPER_SKILL_IDS].sort())) throw new HyperHostError("Host index does not contain exactly the six required skill IDs", 502, "host_skill_set_mismatch");
  for (const skill of data.skills) {
    if (typeof skill.skill_sha256 !== "string" || !/^[a-f0-9]{64}$/.test(skill.skill_sha256) ||
        skill.source_path !== "skills/" + skill.skill_id + "/SKILL.md" || typeof skill.bytes !== "number" || skill.bytes <= 0) {
      throw new HyperHostError("Host index contains malformed skill identity or digest data", 502, "host_skill_record_invalid");
    }
  }
  const requestDigest = sha256(JSON.stringify(args));
  const outputDigest = sha256(JSON.stringify(data.skills));
  const receiptPayload = verifyHostReceipt(data.receipt, context, {
    operation: "INDEX_STATUS", status: "INDEXED", request_id: requestId,
    request_digest_sha256: requestDigest, output_sha256: outputDigest,
  });
  return {
    status: "INDEXED", host_id: EXPECTED.hostId, protocol: EXPECTED.protocol,
    session_id: context.sessionId, baseline_sha: context.config.baselineSha,
    plugin_id: context.config.pluginId, release_id: context.config.releaseId,
    version: context.config.version, package_sha256: context.config.packageSha256,
    skill_count: data.skill_count, skills: data.skills, receipt: data.receipt,
    receipt_id: receiptPayload.receipt_id,
  };
}

export async function dispatchHyperSkill(skillId: HyperSkillId, task: string) {
  if (!(HYPER_SKILL_IDS as readonly string[]).includes(skillId)) throw new HyperHostError("Requested skill is outside the pinned allowlist", 400, "skill_not_allowed");
  if (typeof task !== "string" || task.trim().length < 30 || task.length > 12_000) throw new HyperHostError("Task must contain 30 to 12,000 characters", 400, "task_out_of_bounds");
  const context = await openMcpSession("hyper:invoke");
  const requestId = "hso-invoke-" + randomUUID();
  const scopedTask = "AUTHORITY: HSAR_DELEGATED_P0_READ_ONLY. Do not modify source, repositories, deployments, credentials or external state. Return analysis and evidence only. TASK: " + task;
  const args = { skill_id: skillId, task: scopedTask, target_sha: context.config.baselineSha };
  const data = await callTool(context, "invoke_hyper_skill", args, requestId);
  const taskDigest = sha256(JSON.stringify(args));
  if (data.status !== "DISPATCHED" || data.execution_mode !== "HOST_NATIVE_SKILL_CONTEXT_DISPATCH" ||
      data.semantic_execution !== "CALLER_RUNTIME_REQUIRED" || data.skill_id !== skillId ||
      data.baseline_sha !== context.config.baselineSha || data.plugin_id !== context.config.pluginId ||
      data.release_id !== context.config.releaseId || data.version !== context.config.version ||
      data.package_sha256 !== context.config.packageSha256 || data.task_digest_sha256 !== taskDigest ||
      typeof data.skill_context !== "string" || !data.skill_context.trim()) {
    throw new HyperHostError("Host invocation result does not match the exact dispatch contract", 502, "host_dispatch_contract_mismatch");
  }
  const skillDigest = sha256(data.skill_context);
  if (skillDigest !== data.skill_sha256) throw new HyperHostError("Returned skill context does not match its declared SHA-256", 502, "host_skill_digest_mismatch");
  const receiptPayload = verifyHostReceipt(data.receipt, context, {
    operation: "INVOKE", status: "DISPATCHED", request_id: requestId,
    request_digest_sha256: taskDigest, skill_id: skillId, skill_sha256: skillDigest,
    output_sha256: skillDigest, execution_mode: "HOST_NATIVE_SKILL_CONTEXT_DISPATCH",
  });
  return {
    status: "DISPATCHED", semantic_execution: "CALLER_RUNTIME_REQUIRED",
    execution_mode: data.execution_mode, host_id: EXPECTED.hostId, session_id: context.sessionId,
    target_sha: context.config.baselineSha, plugin_id: context.config.pluginId,
    release_id: context.config.releaseId, version: context.config.version,
    package_sha256: context.config.packageSha256, skill_id: skillId,
    skill_sha256: skillDigest, task_digest_sha256: taskDigest,
    skill_context: data.skill_context, receipt: data.receipt, receipt_id: receiptPayload.receipt_id,
  };
}
