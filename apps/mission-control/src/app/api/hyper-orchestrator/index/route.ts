import { NextResponse } from "next/server";
import { fetchHyperHostIndex, HyperHostError } from "@/lib/hyper-orchestrator-host";
import { HsoMemberAccessError, requireActiveHsoMember } from "@/lib/hso-member";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 30;

export async function GET() {
  try {
    await requireActiveHsoMember();
    const result = await fetchHyperHostIndex();
    return NextResponse.json(result, { headers: { "cache-control": "no-store" } });
  } catch (error) {
    if (error instanceof HsoMemberAccessError) return NextResponse.json({ error: error.code, message: error.message }, { status: error.status });
    if (error instanceof HyperHostError) return NextResponse.json({ error: error.code, message: error.message }, { status: error.status });
    return NextResponse.json({ error: "hyper_host_internal_error" }, { status: 500 });
  }
}
