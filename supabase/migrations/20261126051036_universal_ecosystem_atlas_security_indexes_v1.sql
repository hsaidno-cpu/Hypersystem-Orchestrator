-- RECOVERY CLASS: RECONSTRUCTED_FROM_LIVE_PG_CATALOG
-- Applied version: 20261126051036
-- Indexes, RLS posture, grants and policies were reconstructed from live pg_indexes,
-- pg_policies, relrowsecurity/relforcerowsecurity and role privilege checks on 2026-12-06.
-- This is a replay-equivalent reconstruction, not the byte-identical historical migration.

create index if not exists hso_atlas_resources_commit_idx
  on public.hso_atlas_resources using btree (commit_sha) where commit_sha is not null;
create index if not exists hso_atlas_resources_freshness_idx
  on public.hso_atlas_resources using btree (index_status, reconciled_at desc);
create index if not exists hso_atlas_resources_platform_idx
  on public.hso_atlas_resources using gin (platform_scope);
create index if not exists hso_atlas_resources_search_idx
  on public.hso_atlas_resources using gin (search_vector);
create unique index if not exists hso_atlas_resources_source_canonical_url_uidx
  on public.hso_atlas_resources using btree (source_key, canonical_url)
  where canonical_url is not null and deleted_at is null;
create index if not exists hso_atlas_resources_tags_idx
  on public.hso_atlas_resources using gin (tags);
create index if not exists hso_atlas_resources_type_layer_idx
  on public.hso_atlas_resources using btree (resource_type, layer)
  where deleted_at is null;

create index if not exists hso_atlas_rel_from_idx
  on public.hso_atlas_relationships using btree (from_resource_id, relationship_type)
  where deleted_at is null;
create index if not exists hso_atlas_rel_status_idx
  on public.hso_atlas_relationships using btree (relationship_status, last_verified_at desc);
create index if not exists hso_atlas_rel_to_idx
  on public.hso_atlas_relationships using btree (to_resource_id, relationship_type)
  where deleted_at is null;
create index if not exists hso_atlas_relationships_source_conversation_idx
  on public.hso_atlas_relationships using btree (source_conversation_id)
  where source_conversation_id is not null;

create index if not exists hso_atlas_captures_decision_idx
  on public.hso_atlas_conversation_captures using btree (decision_state, occurred_at desc);
create index if not exists hso_atlas_captures_platform_idx
  on public.hso_atlas_conversation_captures using btree (source_platform, captured_at desc);
create index if not exists hso_atlas_captures_search_idx
  on public.hso_atlas_conversation_captures using gin (search_vector);
create index if not exists hso_atlas_captures_tags_idx
  on public.hso_atlas_conversation_captures using gin (tags);

create index if not exists hso_atlas_conflicts_open_idx
  on public.hso_atlas_conflicts using btree (status, created_at desc);
create index if not exists hso_atlas_conflicts_resource_idx
  on public.hso_atlas_conflicts using btree (resource_id) where resource_id is not null;
create index if not exists hso_atlas_conflicts_source_idx
  on public.hso_atlas_conflicts using btree (source_key) where source_key is not null;

alter table public.hso_atlas_resources enable row level security;
alter table public.hso_atlas_resources force row level security;
alter table public.hso_atlas_relationships enable row level security;
alter table public.hso_atlas_relationships force row level security;
alter table public.hso_atlas_conversation_captures enable row level security;
alter table public.hso_atlas_conversation_captures force row level security;
alter table public.hso_atlas_conflicts enable row level security;
alter table public.hso_atlas_conflicts force row level security;
alter table public.hso_atlas_source_cursors enable row level security;
alter table public.hso_atlas_source_cursors force row level security;

revoke all on table public.hso_atlas_resources from public, anon, authenticated;
revoke all on table public.hso_atlas_relationships from public, anon, authenticated;
revoke all on table public.hso_atlas_conversation_captures from public, anon, authenticated;
revoke all on table public.hso_atlas_conflicts from public, anon, authenticated;
revoke all on table public.hso_atlas_source_cursors from public, anon, authenticated;

grant all on table public.hso_atlas_resources to service_role;
grant all on table public.hso_atlas_relationships to service_role;
grant all on table public.hso_atlas_conversation_captures to service_role;
grant all on table public.hso_atlas_conflicts to service_role;
grant all on table public.hso_atlas_source_cursors to service_role;

drop policy if exists hso_atlas_resources_service_role_all on public.hso_atlas_resources;
create policy hso_atlas_resources_service_role_all on public.hso_atlas_resources
  for all to service_role using (true) with check (true);

drop policy if exists hso_atlas_relationships_service_role_all on public.hso_atlas_relationships;
create policy hso_atlas_relationships_service_role_all on public.hso_atlas_relationships
  for all to service_role using (true) with check (true);

drop policy if exists hso_atlas_conversation_captures_service_role_all on public.hso_atlas_conversation_captures;
create policy hso_atlas_conversation_captures_service_role_all on public.hso_atlas_conversation_captures
  for all to service_role using (true) with check (true);

drop policy if exists hso_atlas_conflicts_service_role_all on public.hso_atlas_conflicts;
create policy hso_atlas_conflicts_service_role_all on public.hso_atlas_conflicts
  for all to service_role using (true) with check (true);

drop policy if exists hso_atlas_source_cursors_service_role_all on public.hso_atlas_source_cursors;
create policy hso_atlas_source_cursors_service_role_all on public.hso_atlas_source_cursors
  for all to service_role using (true) with check (true);
