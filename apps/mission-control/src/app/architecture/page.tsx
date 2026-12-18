import "./architecture.css";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { createSupabaseServerClient } from "@/lib/supabase/server";
import ArchitectureWorkspace from "./architecture-workspace";

export const metadata: Metadata = {
  title: "HSO 360° Architecture Observatory",
  description: "Progressive semantic 3D architecture workspace for Hypersystem Orchestrator.",
  robots: { index: false, follow: false },
};

export default async function ArchitecturePage() {
  const supabase = await createSupabaseServerClient();
  const { data: userData } = await supabase.auth.getUser();
  if (!userData.user) redirect("/login");

  const { data: member } = await supabase
    .from("hso_members")
    .select("active")
    .eq("user_id", userData.user.id)
    .maybeSingle();

  if (!member?.active) redirect("/");
  return (
    <>
      <div style={{ maxWidth: 1900, margin: "0 auto", padding: "12px 22px 0", display: "flex", justifyContent: "flex-end" }}>
        <Link href="/architecture/iewo" style={{ display: "inline-block", border: "1px solid #45658d", borderRadius: 8, padding: "9px 12px", background: "#14253c", color: "#dce8f8", fontSize: 11, fontWeight: 800 }}>
          Open Interactive Engineering Workspace ↗
        </Link>
      </div>
      <ArchitectureWorkspace />
    </>
  );
}
