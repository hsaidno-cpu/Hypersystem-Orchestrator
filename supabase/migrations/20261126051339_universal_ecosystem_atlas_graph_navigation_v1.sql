-- RECOVERY CLASS: RECONSTRUCTED_FROM_LIVE_PG_CATALOG
-- Applied version: 20261126051339
-- View definitions, view options/privileges and function bodies were recovered from pg_get_viewdef,
-- pg_get_functiondef, pg_class.reloptions and privilege checks on 2026-12-06.
-- This is a replay-equivalent reconstruction, not the byte-identical historical migration.

create or replace view public.hso_atlas_graph_edges
with (security_invoker = true)
as
select
  e.id as relationship_id,
  e.external_id as notion_relationship_record_id,
  e.relationship_type,
  e.relationship_name,
  e.relationship_status,
  e.confidence,
  e.evidence_type,
  e.evidence_url,
  e.last_verified_at,
  f.id as from_resource_id,
  f.resource_name as from_resource_name,
  f.resource_type as from_resource_type,
  f.canonical_url as from_canonical_url,
  t.id as to_resource_id,
  t.resource_name as to_resource_name,
  t.resource_type as to_resource_type,
  t.canonical_url as to_canonical_url,
  c.capture_title as source_conversation_title
from public.hso_atlas_relationships e
join public.hso_atlas_resources f on f.id = e.from_resource_id
join public.hso_atlas_resources t on t.id = e.to_resource_id
left join public.hso_atlas_conversation_captures c on c.id = e.source_conversation_id
where e.deleted_at is null and f.deleted_at is null and t.deleted_at is null;

create or replace view public.hso_atlas_source_health
with (security_invoker = true)
as
select
  s.source_key,
  s.display_name,
  s.provider,
  s.enabled,
  s.status as connection_status,
  s.freshness_seconds,
  s.last_sync_at,
  s.last_success_at,
  s.last_complete_at,
  c.run_status as atlas_run_status,
  c.last_attempted_at,
  c.last_successful_at,
  c.pagination_complete,
  c.records_seen,
  c.records_upserted,
  c.last_error,
  case s.source_key
    when 'notion-atlas-resources'::text then (
      select count(*) from public.hso_atlas_resources r
      where r.source_key = s.source_key and r.deleted_at is null
    )
    when 'notion-atlas-relationships'::text then (
      select count(*) from public.hso_atlas_relationships e
      where e.source_key = s.source_key and e.deleted_at is null
    )
    when 'notion-atlas-conversations'::text then (
      select count(*) from public.hso_atlas_conversation_captures x
      where x.source_key = s.source_key and x.deleted_at is null
    )
    else 0::bigint
  end as indexed_records
from public.hso_sources s
left join public.hso_atlas_source_cursors c on c.source_key = s.source_key
where s.source_key like 'notion-atlas-%';

revoke all on table public.hso_atlas_graph_edges from public, anon, authenticated;
revoke all on table public.hso_atlas_source_health from public, anon, authenticated;
grant select on table public.hso_atlas_graph_edges to service_role;
grant select on table public.hso_atlas_source_health to service_role;

create or replace function public.search_hso_atlas(query_text text, result_limit integer default 25)
returns table (
  resource_id uuid,
  source_key text,
  external_id text,
  resource_name text,
  resource_type text,
  canonical_url text,
  lifecycle_status text,
  index_status text,
  rank real
)
language sql
stable
set search_path = ''
as $function$
  select
    r.id,
    r.source_key,
    r.external_id,
    r.resource_name,
    r.resource_type,
    r.canonical_url,
    r.lifecycle_status,
    r.index_status,
    ts_rank(r.search_vector, websearch_to_tsquery('simple', query_text)) as rank
  from public.hso_atlas_resources r
  where r.deleted_at is null
    and r.search_vector @@ websearch_to_tsquery('simple', query_text)
  order by rank desc, r.resource_name asc
  limit greatest(1, least(coalesce(result_limit,25),100));
$function$;

create or replace function public.search_hso_atlas_conversations(query_text text, result_limit integer default 20)
returns table (
  capture_id uuid,
  capture_title text,
  capture_type text,
  decision_state text,
  occurred_at timestamptz,
  summary text,
  confidence text,
  rank real
)
language sql
stable
set search_path = ''
as $function$
  select
    c.id,
    c.capture_title,
    c.capture_type,
    c.decision_state,
    c.occurred_at,
    c.summary,
    c.confidence,
    ts_rank(c.search_vector, websearch_to_tsquery('simple', query_text)) as rank
  from public.hso_atlas_conversation_captures c
  where c.deleted_at is null
    and c.search_vector @@ websearch_to_tsquery('simple', query_text)
  order by rank desc, c.occurred_at desc nulls last
  limit greatest(1, least(coalesce(result_limit,20),100));
$function$;

create or replace function public.traverse_hso_atlas(
  start_resource_id uuid,
  max_depth integer default 2,
  direction_mode text default 'both'
)
returns table (
  depth integer,
  resource_id uuid,
  resource_name text,
  resource_type text,
  canonical_url text,
  via_relationship_type text,
  path uuid[]
)
language sql
stable
set search_path = ''
as $function$
  with recursive walk(resource_id, depth, path, via_relationship_type) as (
    select e.to_resource_id, 1, array[start_resource_id, e.to_resource_id], e.relationship_type
    from public.hso_atlas_relationships e
    where e.from_resource_id = start_resource_id
      and e.relationship_status = 'active'
      and e.deleted_at is null
      and direction_mode in ('both','outgoing')
    union all
    select e.from_resource_id, 1, array[start_resource_id, e.from_resource_id], e.relationship_type
    from public.hso_atlas_relationships e
    where e.to_resource_id = start_resource_id
      and e.relationship_status = 'active'
      and e.deleted_at is null
      and direction_mode in ('both','incoming')
    union all
    select
      case when e.from_resource_id = w.resource_id then e.to_resource_id else e.from_resource_id end,
      w.depth + 1,
      w.path || case when e.from_resource_id = w.resource_id then e.to_resource_id else e.from_resource_id end,
      e.relationship_type
    from walk w
    join public.hso_atlas_relationships e
      on (e.from_resource_id = w.resource_id or (direction_mode = 'both' and e.to_resource_id = w.resource_id))
    where w.depth < greatest(1,least(coalesce(max_depth,2),5))
      and e.relationship_status = 'active'
      and e.deleted_at is null
      and (
        direction_mode = 'both'
        or (direction_mode = 'outgoing' and e.from_resource_id = w.resource_id)
        or (direction_mode = 'incoming' and e.to_resource_id = w.resource_id)
      )
      and not (
        case when e.from_resource_id = w.resource_id then e.to_resource_id else e.from_resource_id end
      ) = any(w.path)
  )
  select
    w.depth,
    r.id,
    r.resource_name,
    r.resource_type,
    r.canonical_url,
    w.via_relationship_type,
    w.path
  from walk w
  join public.hso_atlas_resources r on r.id = w.resource_id
  where r.deleted_at is null
  order by w.depth, r.resource_name;
$function$;

revoke all on function public.search_hso_atlas(text, integer) from public, anon, authenticated;
revoke all on function public.search_hso_atlas_conversations(text, integer) from public, anon, authenticated;
revoke all on function public.traverse_hso_atlas(uuid, integer, text) from public, anon, authenticated;
grant execute on function public.search_hso_atlas(text, integer) to service_role;
grant execute on function public.search_hso_atlas_conversations(text, integer) to service_role;
grant execute on function public.traverse_hso_atlas(uuid, integer, text) to service_role;
