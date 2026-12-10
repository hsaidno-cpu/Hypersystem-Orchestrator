import { NextResponse } from "next/server";
import { dispatchHyperSkill, HYPER_SKILL_IDS, HyperHostError, type HyperSkillId } from "@/lib/hyper-orchestrator-host";
import { HsoMemberAccessError, requireActiveHsoMember } from "@/lib/hso-member";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 30;

export async function POST(request: Request) {
  try {
    await requireActiveHsoMember();
    let body: unknown;
    try { body = await request.json(); }
    catch { return NextResponse.json({ error: "invalid_json_body" }, { status: 400 }); }
    if (!body || typeof body !== "object") return NextResponse.json({ error: "invalid_request_body" }, { status: 400 });
    const input = body as Record<string, unknown>;
    if (typeof input.skill_id !== "string" || !(HYPER_SKILL_IDS as readonly string[]).includes(input.skill_id)) {
      return NextResponse.json({ error: "skill_not_allowed" }, { status: 400 });
    }
    if (typeof input.task !== "string") return NextResponse.json({ error: "task_required" }, { status: 400 });
    const result = await dispatchHyperSkill(input.skill_id as HyperSkillId, input.task);
    return NextResponse.json(result, { headers: { "cache-control": "no-store" } });
  } catch (error) {
    if (error instanceof HsoMemberAccessError) return NextResponse.json({ error: error.code, message: error.message }, { status: error.status });
    if (error instanceof HyperHostError) return NextResponse.json({ error: error.code, message: error.message }, { status: error.status });
    return NextResponse.json({ error: "hyper_host_internal_error" }, { status: 500 });
  }
}
