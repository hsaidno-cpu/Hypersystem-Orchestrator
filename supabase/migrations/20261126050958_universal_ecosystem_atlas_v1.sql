-- RECOVERY CLASS: RECONSTRUCTED_FROM_LIVE_PG_CATALOG
-- Applied version: 20261126050958
-- Original migration bytes were not found in GitHub history. This replay-equivalent baseline
-- was reconstructed from information_schema, pg_constraint, pg_get_expr, and pg_get_triggerdef
-- on 2026-12-06. It is not represented as the byte-identical historical migration.
-- Do not apply to the already-migrated production project. Its migration version is already recorded.

create table if not exists public.hso_atlas_resources (
  id uuid not null default gen_random_uuid(),
  source_key text not null,
  external_id text not null,
  resource_name text not null,
  resource_type text not null,
  layer text,
  canonical_url text,
  alternate_urls text[] not null default '{}'::text[],
  authority_system text,
  authority_record_id text,
  repository_url text,
  branch_ref text,
  commit_sha text,
  source_path_symbol text,
  version text,
  platform_scope text[] not null default '{}'::text[],
  lifecycle_status text not null default 'unknown'::text,
  index_status text not null default 'pending'::text,
  capture_depth text not null default 'metadata_only'::text,
  content_hash text,
  source_revision text,
  source_updated_at timestamptz,
  indexed_at timestamptz,
  reconciled_at timestamptz,
  owner_maintainer text,
  confidence text not null default 'unverified'::text,
  tags text[] not null default '{}'::text[],
  notes_limitations text,
  payload jsonb not null default '{}'::jsonb,
  search_vector tsvector generated always as (
    ((((((setweight(to_tsvector('simple'::regconfig, coalesce(resource_name, ''::text)), 'A'::"char")
      || setweight(to_tsvector('simple'::regconfig, coalesce(resource_type, ''::text)), 'A'::"char"))
      || setweight(to_tsvector('simple'::regconfig, coalesce(canonical_url, ''::text)), 'B'::"char"))
      || setweight(to_tsvector('simple'::regconfig, coalesce(repository_url, ''::text)), 'B'::"char"))
      || setweight(to_tsvector('simple'::regconfig, coalesce(authority_record_id, ''::text)), 'A'::"char"))
      || setweight(to_tsvector('simple'::regconfig, coalesce(source_path_symbol, ''::text)), 'C'::"char"))
      || setweight(to_tsvector('simple'::regconfig, coalesce(notes_limitations, ''::text)), 'D'::"char"))
  ) stored,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz,
  constraint hso_atlas_resources_pkey primary key (id),
  constraint hso_atlas_resources_source_key_external_id_key unique (source_key, external_id),
  constraint hso_atlas_resources_confidence_ck check (confidence = any (array['high'::text,'medium'::text,'low'::text,'unverified'::text])),
  constraint hso_atlas_resources_index_status_ck check (index_status = any (array['pending'::text,'indexed'::text,'partial'::text,'stale'::text,'conflicted'::text,'inaccessible'::text])),
  constraint hso_atlas_resources_source_key_fkey foreign key (source_key) references public.hso_sources(source_key)
);

create table if not exists public.hso_atlas_conversation_captures (
  id uuid not null default gen_random_uuid(),
  source_key text not null,
  external_id text not null,
  capture_title text not null,
  capture_type text not null,
  source_platform text not null,
  conversation_url text,
  session_id text,
  occurred_at timestamptz,
  captured_at timestamptz not null default now(),
  summary text,
  detail_level text not null default 'detailed_structured'::text,
  decision_state text not null default 'discussed'::text,
  evidence_class text not null default 'unverified'::text,
  confidence text not null default 'unverified'::text,
  capture_status text not null default 'captured'::text,
  content_hash text,
  raw_content_ref text,
  structured_content jsonb not null default '{}'::jsonb,
  redacted_body text,
  follow_up_actions text,
  tags text[] not null default '{}'::text[],
  redaction_status text not null default 'unknown'::text,
  search_vector tsvector generated always as (
    (((setweight(to_tsvector('simple'::regconfig, coalesce(capture_title, ''::text)), 'A'::"char")
      || setweight(to_tsvector('simple'::regconfig, coalesce(summary, ''::text)), 'B'::"char"))
      || setweight(to_tsvector('simple'::regconfig, coalesce(redacted_body, ''::text)), 'C'::"char"))
      || setweight(to_tsvector('simple'::regconfig, coalesce(follow_up_actions, ''::text)), 'D'::"char"))
  ) stored,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz,
  constraint hso_atlas_conversation_captures_pkey primary key (id),
  constraint hso_atlas_conversation_captures_source_key_external_id_key unique (source_key, external_id),
  constraint hso_atlas_capture_confidence_ck check (confidence = any (array['high'::text,'medium'::text,'low'::text,'unverified'::text])),
  constraint hso_atlas_capture_decision_ck check (decision_state = any (array['proposal'::text,'discussed'::text,'accepted'::text,'rejected'::text,'superseded'::text,'open'::text,'not_a_decision'::text])),
  constraint hso_atlas_capture_redaction_ck check (redaction_status = any (array['reviewed'::text,'not_needed'::text,'required'::text,'unknown'::text])),
  constraint hso_atlas_capture_state_ck check (capture_status = any (array['captured'::text,'needs_review'::text,'partial'::text,'redacted'::text,'failed'::text])),
  constraint hso_atlas_conversation_captures_source_key_fkey foreign key (source_key) references public.hso_sources(source_key)
);

create table if not exists public.hso_atlas_relationships (
  id uuid not null default gen_random_uuid(),
  source_key text not null,
  external_id text not null,
  relationship_name text not null,
  relationship_type text not null,
  from_resource_id uuid not null,
  to_resource_id uuid not null,
  evidence_url text,
  evidence_note text,
  evidence_type text not null default 'unverified'::text,
  confidence text not null default 'unverified'::text,
  relationship_status text not null default 'unverified'::text,
  discovery_method text not null default 'source_scan'::text,
  source_conversation_id uuid,
  valid_from timestamptz,
  valid_until timestamptz,
  last_verified_at timestamptz,
  content_hash text,
  payload jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz,
  constraint hso_atlas_relationships_pkey primary key (id),
  constraint hso_atlas_relationships_source_key_external_id_key unique (source_key, external_id),
  constraint hso_atlas_relationship_confidence_ck check (confidence = any (array['high'::text,'medium'::text,'low'::text,'unverified'::text])),
  constraint hso_atlas_relationship_no_self_edge_ck check (from_resource_id <> to_resource_id),
  constraint hso_atlas_relationship_status_ck check (relationship_status = any (array['active'::text,'proposed'::text,'invalid'::text,'superseded'::text,'unverified'::text])),
  constraint hso_atlas_relationship_validity_ck check (valid_until is null or valid_from is null or valid_until >= valid_from),
  constraint hso_atlas_relationships_from_resource_id_fkey foreign key (from_resource_id) references public.hso_atlas_resources(id),
  constraint hso_atlas_relationships_to_resource_id_fkey foreign key (to_resource_id) references public.hso_atlas_resources(id),
  constraint hso_atlas_relationships_source_conversation_id_fkey foreign key (source_conversation_id) references public.hso_atlas_conversation_captures(id),
  constraint hso_atlas_relationships_source_key_fkey foreign key (source_key) references public.hso_sources(source_key)
);

create table if not exists public.hso_atlas_conflicts (
  id uuid not null default gen_random_uuid(),
  conflict_key text not null,
  conflict_type text not null,
  source_key text,
  external_id text,
  resource_id uuid,
  status text not null default 'open'::text,
  summary text not null,
  candidate_values jsonb not null default '[]'::jsonb,
  resolution text,
  resolution_evidence_url text,
  resolved_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint hso_atlas_conflicts_pkey primary key (id),
  constraint hso_atlas_conflicts_conflict_key_key unique (conflict_key),
  constraint hso_atlas_conflict_status_ck check (status = any (array['open'::text,'under_review'::text,'resolved'::text,'accepted_with_risk'::text,'dismissed'::text])),
  constraint hso_atlas_conflicts_resource_id_fkey foreign key (resource_id) references public.hso_atlas_resources(id),
  constraint hso_atlas_conflicts_source_key_fkey foreign key (source_key) references public.hso_sources(source_key)
);

create table if not exists public.hso_atlas_source_cursors (
  source_key text not null,
  page_cursor jsonb,
  last_attempted_at timestamptz,
  last_successful_at timestamptz,
  pagination_complete boolean not null default false,
  records_seen integer not null default 0,
  records_upserted integer not null default 0,
  scope_hash text,
  run_status text not null default 'not_configured'::text,
  last_error text,
  updated_at timestamptz not null default now(),
  constraint hso_atlas_source_cursors_pkey primary key (source_key),
  constraint hso_atlas_cursor_counts_ck check (records_seen >= 0 and records_upserted >= 0),
  constraint hso_atlas_cursor_status_ck check (run_status = any (array['not_configured'::text,'idle'::text,'running'::text,'complete'::text,'partial'::text,'failed'::text,'needs_attention'::text])),
  constraint hso_atlas_source_cursors_source_key_fkey foreign key (source_key) references public.hso_sources(source_key)
);

create or replace function public.hso_atlas_touch_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $function$
begin
  new.updated_at = now();
  return new;
end;
$function$;

drop trigger if exists hso_atlas_resources_touch_updated_at on public.hso_atlas_resources;
create trigger hso_atlas_resources_touch_updated_at before update on public.hso_atlas_resources
for each row execute function public.hso_atlas_touch_updated_at();

drop trigger if exists hso_atlas_relationships_touch_updated_at on public.hso_atlas_relationships;
create trigger hso_atlas_relationships_touch_updated_at before update on public.hso_atlas_relationships
for each row execute function public.hso_atlas_touch_updated_at();

drop trigger if exists hso_atlas_conversation_captures_touch_updated_at on public.hso_atlas_conversation_captures;
create trigger hso_atlas_conversation_captures_touch_updated_at before update on public.hso_atlas_conversation_captures
for each row execute function public.hso_atlas_touch_updated_at();

drop trigger if exists hso_atlas_conflicts_touch_updated_at on public.hso_atlas_conflicts;
create trigger hso_atlas_conflicts_touch_updated_at before update on public.hso_atlas_conflicts
for each row execute function public.hso_atlas_touch_updated_at();
