import "./architecture.css";
import type { Metadata } from "next";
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
  return <ArchitectureWorkspace />;
}