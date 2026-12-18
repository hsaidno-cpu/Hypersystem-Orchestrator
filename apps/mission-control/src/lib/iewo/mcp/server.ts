import { readFile } from "node:fs/promises";
import path from "node:path";
import { McpServer } from "@modelcontextprotocol/server";
import {
  registerAppResource,
  registerAppTool,
  RESOURCE_MIME_TYPE,
} from "@modelcontextprotocol/ext-apps/server";
import { z } from "zod";
import { runInIsolatedSandbox } from "../runner";

export const IEWO_RESOURCE_URI = "ui://iewo/engineering-workspace.html";

function jsonText(value: unknown) {
  return { content: [{ type: "text" as const, text: JSON.stringify(value, null, 2) }] };
}

function runnerConfigured(): boolean {
  return Boolean(
    process.env.VERCEL_TOKEN &&
    process.env.VERCEL_TEAM_ID &&
    process.env.VERCEL_PROJECT_ID &&
    /^.+@sha256:[a-f0-9]{64}$/i.test(process.env.IEWO_SANDBOX_IMAGE ?? ""),
  );
}

function appUiMetadata() {
  return { ui: { resourceUri: IEWO_RESOURCE_URI } };
}

function validateArtifact(artifact: Record<string, unknown>) {
  const errors: string[] = [];
  if (typeof artifact.artifact_id !== "string" || !artifact.artifact_id.trim()) errors.push("artifact_id is required.");
  if (typeof artifact.artifact_type !== "string" || !artifact.artifact_type.trim()) errors.push("artifact_type is required.");
  if (typeof artifact.title !== "string" || !artifact.title.trim()) errors.push("title is required.");
  if (artifact.lifecycle_state && artifact.lifecycle_state !== "LOCAL_DRAFT" && artifact.lifecycle_state !== "PROPOSED") {
    errors.push("This workspace validator only accepts LOCAL_DRAFT or PROPOSED artifacts.");
  }
  if (!("source_of_truth" in artifact)) errors.push("source_of_truth must be explicit, even when null.");
  if (!("source_revision" in artifact)) errors.push("source_revision must be explicit, even when null.");
  return { valid: errors.length === 0, errors, mutationPerformed: false };
}

export function createIewoMcpServer(): McpServer {
  const server = new McpServer({ name: "interactive-engineering-workspace", version: "0.2.0" });

  registerAppTool(
    server,
    "iewo_workspace_status",
    {
      title: "Open Interactive Engineering Workspace",
      description: "Open the IEWO specialist engineering workspace and report its current HSO governance boundary.",
      inputSchema: z.object({}),
      _meta: { ui: appUiMetadata() },
    },
    async () => jsonText({
      name: "Interactive Engineering Workspace Orchestrator",
      version: "0.2.0",
      status: "PROPOSED_SPECIALIST",
      missionControlPath: "/architecture/iewo",
      architectureWorkspace: "REUSED_EXISTING_MISSION_CONTROL_COMPONENT",
      canonicalPluginIdentities: 28,
      registered: false,
      dispatchCapability: false,
      active: false,
      providers: [
        { id: "GitHub", state: process.env.GITHUB_TOKEN ? "CREDENTIAL_PRESENT_ADAPTER_GATED" : "NOT_CONFIGURED", detail: "Repository content, branch and commit history; writes require a canonical HSO operation lease and exact blob SHA." },
        { id: "Notion", state: process.env.NOTION_TOKEN ? "CREDENTIAL_PRESENT_ADAPTER_GATED" : "NOT_CONFIGURED", detail: "Cursor pagination and content read-back; requires HSO operation lease because Notion has no atomic revision compare-and-swap." },
        { id: "Supabase", state: process.env.NEXT_PUBLIC_SUPABASE_URL ? "PROJECT_CONFIGURED_USER_AUTH_REQUIRED" : "NOT_CONFIGURED", detail: "Range pagination and version-conditional row update; requires user-scoped token, RLS and HSO operation lease." },
      ],
      runner: runnerConfigured() ? "CONFIGURED_CREDENTIALS_REQUIRE_HOST_TEST" : "NOT_CONFIGURED",
      sourceWritesEnabled: false,
      reason: "No provider mutation tools are exposed until a real HSO/HACP OperationAuthority bridge and exact-host verification are present. IEWO does not own HSO dispatch or approvals.",
    }),
  );

  registerAppTool(
    server,
    "iewo_validate_artifact",
    {
      title: "Validate engineering artefact",
      description: "Validate a local IEWO artifact envelope. This is a read-only validation and does not write provider data.",
      inputSchema: z.object({
        artifact: z.record(z.string(), z.unknown()),
      }),
      _meta: { ui: appUiMetadata() },
    },
    async ({ artifact }) => jsonText(validateArtifact(artifact)),
  );

  registerAppTool(
    server,
    "iewo_prepare_provider_plan",
    {
      title: "Prepare provider synchronization plan",
      description: "Prepare a non-mutating provider plan. It never writes to GitHub, Notion or Supabase.",
      inputSchema: z.object({
        provider: z.enum(["github", "notion", "supabase"]),
        target: z.string().min(1).max(512),
        expectedRevision: z.string().max(256).nullable().optional(),
      }),
      _meta: { ui: appUiMetadata() },
    },
    async ({ provider, target, expectedRevision }) => jsonText({
      status: "PLAN_ONLY",
      provider,
      target,
      expectedRevision: expectedRevision ?? null,
      nextSteps: ["Read authoritative provider revision", "Bind HSO Action ID and exact scope digest", "Verify GOV-01 approval where consequential", "Acquire canonical HSO/HACP operation lease", "Write through the source-specific adapter", "Read back stable ID, revision and content digest"],
      idempotency: "SHA-256 operation key derived from provider, target, operation, base revision, content digest, Action ID and scope digest.",
      conflictPolicy: "Fail closed. No global last-write-wins.",
      mutationPerformed: false,
    }),
  );

  registerAppTool(
    server,
    "iewo_run_bounded_code",
    {
      title: "Run code in isolated sandbox",
      description: "Run small Python or JavaScript snippets in a disposable, no-network sandbox. Requires the server-side Vercel Sandbox configuration.",
      inputSchema: z.object({
        language: z.enum(["python", "javascript"]),
        code: z.string().min(1).max(65_536),
        timeoutMs: z.number().int().min(1_000).max(15_000).optional(),
      }),
      _meta: { ui: appUiMetadata() },
    },
    async ({ language, code, timeoutMs }) => jsonText(await runInIsolatedSandbox({ language, code, timeoutMs })),
  );

  registerAppResource(
    server,
    IEWO_RESOURCE_URI,
    "IEWO Engineering Workspace",
    { mimeType: RESOURCE_MIME_TYPE },
    async () => {
      const htmlPath = path.join(process.cwd(), "public", "iewo", "mcp-app.html");
      const html = await readFile(htmlPath, "utf8");
      return {
        contents: [{ uri: IEWO_RESOURCE_URI, mimeType: RESOURCE_MIME_TYPE, text: html }],
      };
    },
  );

  return server;
}
