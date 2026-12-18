import { timingSafeEqual } from "node:crypto";
import { createMcpHandler } from "@modelcontextprotocol/server";
import { createIewoMcpServer } from "@/lib/iewo/mcp/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

function secureEquals(left: string, right: string): boolean {
  const a = Buffer.from(left);
  const b = Buffer.from(right);
  if (a.length !== b.length) return false;
  return timingSafeEqual(a, b);
}

function jsonError(status: number, code: string, message: string) {
  return Response.json({ error: { code, message } }, { status });
}

export async function POST(request: Request) {
  const configuredToken = process.env.IEWO_MCP_BEARER_TOKEN;
  const allowedHosts = (process.env.IEWO_MCP_ALLOWED_HOSTS ?? "")
    .split(",").map((item) => item.trim().toLowerCase()).filter(Boolean);

  if (!configuredToken || configuredToken.length < 32 || allowedHosts.length === 0) {
    return jsonError(503, "MCP_HOST_NOT_CONFIGURED", "IEWO MCP is fail-closed until a bearer token and explicit host allowlist are configured.");
  }

  const host = (request.headers.get("host") ?? "").toLowerCase();
  if (!allowedHosts.includes(host)) {
    return jsonError(403, "HOST_NOT_ALLOWED", "Request host is not in the IEWO MCP allowlist.");
  }

  const auth = request.headers.get("authorization") ?? "";
  const suppliedToken = auth.startsWith("Bearer ") ? auth.slice(7) : "";
  if (!suppliedToken || !secureEquals(suppliedToken, configuredToken)) {
    return jsonError(401, "UNAUTHORIZED", "A valid IEWO MCP bearer token is required.");
  }

  const handler = createMcpHandler(() => createIewoMcpServer());
  return handler.fetch(request);
}
