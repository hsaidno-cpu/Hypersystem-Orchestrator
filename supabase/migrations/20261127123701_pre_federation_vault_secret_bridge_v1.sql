-- RECOVERY CLASS: RECONSTRUCTED_FROM_LIVE_FUNCTION_DEFINITION_AND_ACL
-- Applied version: 20261127123701
-- Function body recovered from pg_get_functiondef(public.pre_federation_get_secret(text)).
-- ACL read back from pg_proc.proacl / has_function_privilege on 2026-12-06.
-- No secret values are stored in this migration. The function is SECURITY DEFINER but is
-- executable only by service_role; anon/authenticated execution was verified false.

create or replace function public.pre_federation_get_secret(secret_name text)
returns text
language sql
stable
security definer
set search_path = ''
as $function$
  select ds.decrypted_secret
  from vault.decrypted_secrets as ds
  where ds.name = secret_name
  order by ds.created_at desc
  limit 1
$function$;

revoke all on function public.pre_federation_get_secret(text) from public;
revoke all on function public.pre_federation_get_secret(text) from anon, authenticated;
grant execute on function public.pre_federation_get_secret(text) to service_role;
