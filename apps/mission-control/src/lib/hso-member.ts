import { createSupabaseServerClient } from "@/lib/supabase/server";

export class HsoMemberAccessError extends Error {
  status: number; code: string;
  constructor(message: string, status: number, code: string) {
    super(message); this.name = "HsoMemberAccessError"; this.status = status; this.code = code;
  }
}
export async function requireActiveHsoMember() {
  const supabase = await createSupabaseServerClient();
  const { data: userData, error: authError } = await supabase.auth.getUser();
  if (authError || !userData.user) throw new HsoMemberAccessError("An authenticated HSO session is required", 401, "unauthorized");
  const { data: member, error: memberError } = await supabase.from("hso_members")
    .select("role,active").eq("user_id", userData.user.id).maybeSingle();
  if (memberError || !member?.active) throw new HsoMemberAccessError("An active HSO membership is required", 403, "not_an_active_hso_member");
  return { userId: userData.user.id, role: member.role as string };
}
