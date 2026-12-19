import "../architecture.css";
import "./iewo.css";
import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { createSupabaseServerClient } from "@/lib/supabase/server";
import IewoWorkspace from "./iewo-workspace";

export const metadata: Metadata = {
  title: "IEWO Engineering Workspace · HSO Mission Control",
  description: "Interactive engineering workspace using the existing HSO Architecture Workspace and bounded provider adapters.",
  robots: { index: false, follow: false },
};

export default async function IewoPage() {
  const supabase = await createSupabaseServerClient();
  const { data: userData } = await supabase.auth.getUser();
  if (!userData.user) redirect("/login");

  const { data: member } = await supabase
    .from("hso_members")
    .select("active")
    .eq("user_id", userData.user.id)
    .maybeSingle();

  if (!member?.active) redirect("/");
  return <IewoWorkspace />;
}
