import { NextResponse } from "next/server";
import { createSupabaseServerClient } from "@/lib/supabase/server";
import { runInIsolatedSandbox } from "@/lib/iewo/runner";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(request: Request) {
  const supabase = await createSupabaseServerClient();
  const { data: userData } = await supabase.auth.getUser();
  if (!userData.user) return NextResponse.json({ error: "UNAUTHENTICATED" }, { status: 401 });

  const { data: member } = await supabase
    .from("hso_members")
    .select("active")
    .eq("user_id", userData.user.id)
    .maybeSingle();
  if (!member?.active) return NextResponse.json({ error: "NOT_AUTHORIZED" }, { status: 403 });

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "INVALID_JSON" }, { status: 400 });
  }
  if (!body || typeof body !== "object") {
    return NextResponse.json({ error: "INVALID_REQUEST" }, { status: 400 });
  }
  const input = body as { language?: unknown; code?: unknown; timeoutMs?: unknown };
  if (!["python", "javascript"].includes(String(input.language)) || typeof input.code !== "string") {
    return NextResponse.json({ error: "INVALID_RUN_REQUEST" }, { status: 400 });
  }
  if (Buffer.byteLength(input.code, "utf8") > 65_536) return NextResponse.json({ error: "CODE_TOO_LARGE" }, { status: 413 });

  const result = await runInIsolatedSandbox({
    language: input.language as "python" | "javascript",
    code: input.code,
    timeoutMs: typeof input.timeoutMs === "number" ? input.timeoutMs : undefined,
  });
  const status = result.status === "RUNNER_NOT_CONFIGURED" ? 503 : 200;
  return NextResponse.json(result, { status });
}
