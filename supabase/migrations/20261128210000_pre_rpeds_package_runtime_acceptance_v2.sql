-- Separate package CI acceptance from live host runtime verification.
-- Raw historical test_results and receipt_payload are preserved. A separately verified run
-- attestation is required before any historical receipt can become PACKAGE_ACCEPTED.

alter table public.pre_host_adoption_receipts
  add column if not exists runtime_invocation_ref text,
  add column if not exists verification_scope text not null default 'HELD',
  add column if not exists acceptance_evidence jsonb not null default '{}'::jsonb;

create table if not exists public.pre_host_adoption_receipt_classifications (
  id uuid primary key default gen_random_uuid(),
  migration_key text not null,
  receipt_id uuid not null references public.pre_host_adoption_receipts(id),
  event_id text not null,
  host_id text not null,
  original_adoption_state text not null,
  original_deployment_ref text,
  original_readback_version text,
  original_readback_digest text,
  original_artifact_sha256 text not null,
  original_test_results jsonb not null,
  original_receipt_payload jsonb not null,
  original_reason text,
  original_host_sync_state text,
  original_host_current_kernel_version text,
  original_host_current_release_id text,
  original_host_last_adopted_at timestamptz,
  canonical_release_version text,
  canonical_release_id text,
  canonical_artifact_sha256 text,
  readback_version_matches boolean not null,
  readback_digest_matches boolean not null,
  all_tests_pass boolean not null,
  evidence_refs jsonb not null,
  evidence_refs_have_github_run_origin boolean not null,
  trusted_run_attestation_matches boolean not null,
  classification_state text not null check (classification_state in ('PACKAGE_ACCEPTED','HELD')),
  classification_reason text not null,
  classification_evidence jsonb not null default '{}'::jsonb,
  classified_at timestamptz not null default now(),
  unique (migration_key, receipt_id)
);

create index if not exists pre_host_adoption_receipt_classifications_receipt_idx
  on public.pre_host_adoption_receipt_classifications(receipt_id, classified_at desc);

create table if not exists public.pre_host_ci_run_attestations (
  id uuid primary key default gen_random_uuid(),
  repository_id bigint not null, repository_full_name text not null, head_repository_id bigint not null,
  workflow_path text not null, head_branch text not null, event_name text not null,
  run_id bigint not null, run_url text not null, head_sha text not null,
  run_status text not null, conclusion text not null, required_job_results jsonb not null,
  verified_at timestamptz not null default now(), verification_source text not null,
  unique (repository_id,run_id), check(head_repository_id>0),
  check(jsonb_typeof(required_job_results)='array' and jsonb_array_length(required_job_results)>0)
);
create table if not exists public.pre_host_ci_workflow_policies (
  host_id text primary key references public.pre_host_subscriptions(host_id) on delete restrict,
  repository_id bigint not null, repository_full_name text not null, workflow_path text not null,
  branch text not null, allowed_events jsonb not null, required_job_names jsonb not null,
  enabled boolean not null default false, created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check(repository_id>0),
  check(jsonb_typeof(allowed_events)='array' and jsonb_array_length(allowed_events)>0),
  check(jsonb_typeof(required_job_names)='array' and jsonb_array_length(required_job_names)>0)
);
alter table public.pre_host_ci_workflow_policies enable row level security;
revoke all on table public.pre_host_ci_workflow_policies from anon,authenticated;
grant select on table public.pre_host_ci_workflow_policies to service_role;
-- A.S.F.R.E.E is the only host with exact API read-back evidence for its CI workflow policy.
-- All other hosts fail closed until separately reviewed.
insert into public.pre_host_ci_workflow_policies(host_id,repository_id,repository_full_name,workflow_path,branch,allowed_events,required_job_names,enabled)
values('asfree-rpeds',1464069866,'hsaidno-cpu/A.S.F.R.E.E',
 '.github/workflows/pre-rpeds-host-adopt.yml','main','["workflow_dispatch"]'::jsonb,'["accept-release"]'::jsonb,true)
on conflict(host_id) do nothing;


alter table public.pre_host_adoption_receipt_classifications enable row level security;
alter table public.pre_host_ci_run_attestations enable row level security;
revoke all on table public.pre_host_adoption_receipt_classifications from anon, authenticated;
revoke all on table public.pre_host_ci_run_attestations from anon, authenticated;
revoke update, delete on table public.pre_host_adoption_receipt_classifications from service_role;
revoke update, delete on table public.pre_host_ci_run_attestations from service_role;
grant select, insert on table public.pre_host_adoption_receipt_classifications to service_role;
grant select, insert on table public.pre_host_ci_run_attestations to service_role;

-- Exact source evidence independently read from GitHub Actions API on 2026-11-30:
-- public A.S.F.R.E.E repo, host-acceptance workflow, completed/success, exact run and head SHA.
insert into public.pre_host_ci_run_attestations(
 repository_id,repository_full_name,head_repository_id,workflow_path,head_branch,event_name,
 run_id,run_url,head_sha,run_status,conclusion,required_job_results,verification_source
) values(
 1464069866,'hsaidno-cpu/A.S.F.R.E.E',1464069866,'.github/workflows/pre-rpeds-host-adopt.yml',
 'main','workflow_dispatch',46037511347,
 'https://github.com/hsaidno-cpu/A.S.F.R.E.E/actions/runs/46037511347',
 'e71d367a0ba837ae5eeaed0323d58ca70c4bcdb0','completed','success',
 '[{"name":"accept-release","job_id":140636559766,"status":"completed","conclusion":"success"}]'::jsonb,
 'GITHUB_ACTIONS_RUN_AND_JOBS_API_READBACK_2026-12-01'
)
on conflict (repository_id, run_id) do nothing;

with legacy as (
  select r.*,
    h.sync_state as host_sync_state,
    h.current_kernel_version as host_current_kernel_version,
    h.current_release_id as host_current_release_id,
    h.last_adopted_at as host_last_adopted_at,
    h.repository_url as host_repository_url,
    k.release_version as canonical_release_version,
    k.release_id as canonical_release_id,
    k.artifact_sha256 as canonical_artifact_sha256,
    k.processing_state as canonical_release_state,
    (r.readback_version is not null and r.readback_version is not distinct from k.release_version)
      as readback_version_matches,
    (r.readback_digest is not null and r.readback_digest is not distinct from k.artifact_sha256
      and r.artifact_sha256 is not distinct from k.artifact_sha256) as readback_digest_matches,
    case when jsonb_typeof(r.test_results) = 'array' then
      jsonb_array_length(r.test_results) > 0
      and not exists (
        select 1 from jsonb_array_elements(r.test_results) as tests(item)
        where jsonb_typeof(tests.item) <> 'object' or tests.item->>'status' is distinct from 'PASS'
      )
      else false end as all_tests_pass,
    coalesce((
      select jsonb_agg(tests.item->'evidence_ref')
      from jsonb_array_elements(
        case when jsonb_typeof(r.test_results) = 'array' then r.test_results else '[]'::jsonb end
      ) as tests(item) where tests.item ? 'evidence_ref'
    ), '[]'::jsonb) as evidence_refs,
    case when jsonb_typeof(r.test_results) = 'array' then
      jsonb_array_length(r.test_results) > 0
      and h.repository_url is not null
      and not exists (
        select 1 from jsonb_array_elements(r.test_results) as tests(item)
        where coalesce(tests.item->>'evidence_ref','') !~ '^https://github[.]com/[^/]+/[^/]+/actions/runs/[0-9]+/?$'
          or split_part(
            regexp_replace(tests.item->>'evidence_ref','^https://github[.]com/',''),
            '/actions/runs/', 1
          ) <> regexp_replace(rtrim(h.repository_url,'/'), '^https://github[.]com/','')
      )
      else false end as evidence_refs_have_github_run_origin,
    case when jsonb_typeof(r.test_results) = 'array' then
      jsonb_array_length(r.test_results) > 0
      and h.repository_url is not null
      and (select count(distinct tests.item->>'evidence_ref')
           from jsonb_array_elements(r.test_results) as tests(item)) = 1
      and exists (
        select 1
        from public.pre_host_ci_run_attestations a
        where a.repository_full_name = regexp_replace(rtrim(h.repository_url,'/'), '^https://github[.]com/','')
          and a.repository_id = 1464069866
          and a.workflow_path = '.github/workflows/pre-rpeds-host-adopt.yml'
          and a.run_url = (
            select tests.item->>'evidence_ref'
            from jsonb_array_elements(r.test_results) as tests(item)
            limit 1
          )
          and a.head_sha = split_part(coalesce(r.commit_ref,''), '/commit/', 2)
          and a.head_repository_id = 1464069866
          and a.head_branch = 'main'
          and a.event_name = 'workflow_dispatch'
          and a.required_job_results @> '[{"name":"accept-release","status":"completed","conclusion":"success"}]'::jsonb
          and a.run_status = 'completed'
          and a.conclusion = 'success'
      )
      else false end as trusted_run_attestation_matches
  from public.pre_host_adoption_receipts r
  left join public.pre_host_subscriptions h on h.host_id = r.host_id
  left join public.pre_kernel_releases k on k.event_id = r.event_id
  where r.adoption_state = 'VERIFIED'
),
classified as (
  select legacy.*,
    case
      when legacy.deployment_ref is not null then 'HELD'
      when legacy.canonical_release_state is distinct from 'RELEASED' then 'HELD'
      when not coalesce(legacy.readback_version_matches,false)
        or not coalesce(legacy.readback_digest_matches,false) then 'HELD'
      when not coalesce(legacy.all_tests_pass,false) then 'HELD'
      when not coalesce(legacy.evidence_refs_have_github_run_origin,false) then 'HELD'
      when not coalesce(legacy.trusted_run_attestation_matches,false) then 'HELD'
      else 'PACKAGE_ACCEPTED'
    end as result_state
  from legacy
)
insert into public.pre_host_adoption_receipt_classifications (
  migration_key, receipt_id, event_id, host_id, original_adoption_state,
  original_deployment_ref, original_readback_version, original_readback_digest,
  original_artifact_sha256, original_test_results, original_receipt_payload,
  original_reason, original_host_sync_state, original_host_current_kernel_version,
  original_host_current_release_id, original_host_last_adopted_at,
  canonical_release_version, canonical_release_id, canonical_artifact_sha256,
  readback_version_matches, readback_digest_matches, all_tests_pass,
  evidence_refs, evidence_refs_have_github_run_origin, trusted_run_attestation_matches,
  classification_state, classification_reason, classification_evidence
)
select
  '20261128210000_pre_rpeds_package_runtime_acceptance_v2',
  classified.id, classified.event_id, classified.host_id, classified.adoption_state,
  classified.deployment_ref, classified.readback_version, classified.readback_digest,
  classified.artifact_sha256, classified.test_results, classified.receipt_payload,
  classified.reason, classified.host_sync_state, classified.host_current_kernel_version,
  classified.host_current_release_id, classified.host_last_adopted_at,
  classified.canonical_release_version, classified.canonical_release_id, classified.canonical_artifact_sha256,
  coalesce(classified.readback_version_matches,false),
  coalesce(classified.readback_digest_matches,false),
  coalesce(classified.all_tests_pass,false),
  classified.evidence_refs,
  coalesce(classified.evidence_refs_have_github_run_origin,false),
  coalesce(classified.trusted_run_attestation_matches,false),
  classified.result_state,
  case
    when classified.result_state = 'PACKAGE_ACCEPTED'
      then 'PACKAGE_ACCEPTED: canonical readback matches, every original test passed, and the registered host CI run has an API-verified successful attestation. This is not live runtime verification.'
    when classified.deployment_ref is not null
      then 'HELD: deployment_ref exists without a runtime invocation proof; deployment is not reclassified as package-only.'
    when not coalesce(classified.readback_version_matches,false)
      or not coalesce(classified.readback_digest_matches,false)
      then 'HELD: readback version/digest does not match the canonical release.'
    when not coalesce(classified.all_tests_pass,false)
      then 'HELD: original test evidence is empty, malformed or not all PASS.'
    when not coalesce(classified.evidence_refs_have_github_run_origin,false)
      then 'HELD: evidence references do not match the registered host GitHub Actions origin.'
    else 'HELD: no matching independent GitHub Actions run attestation was available.'
  end,
  case when classified.result_state = 'PACKAGE_ACCEPTED' then (
    select jsonb_build_object(
      'repository_id', a.repository_id,
      'repository_full_name', a.repository_full_name,
      'workflow_path', a.workflow_path,
      'run_id', a.run_id,
      'run_url', a.run_url,
      'head_sha', a.head_sha,
      'head_repository_id', a.head_repository_id,
      'head_branch', a.head_branch,
      'event_name', a.event_name,
      'required_job_results', a.required_job_results,
      'run_status', a.run_status,
      'conclusion', a.conclusion,
      'verification_source', a.verification_source,
      'verified_at', a.verified_at,
      'normalized_test_results', (
        select jsonb_agg(
          case when jsonb_typeof(tests.item) = 'object'
            then tests.item || jsonb_build_object('scope','PACKAGE_CI')
            else tests.item end
        )
        from jsonb_array_elements(classified.test_results) as tests(item)
      )
    )
    from public.pre_host_ci_run_attestations a
    where a.repository_id = 1464069866
      and a.repository_full_name = regexp_replace(rtrim(classified.host_repository_url,'/'), '^https://github[.]com/','')
      and a.workflow_path = '.github/workflows/pre-rpeds-host-adopt.yml'
      and a.run_url = (
        select tests.item->>'evidence_ref'
        from jsonb_array_elements(classified.test_results) as tests(item)
        limit 1
      )
      and a.head_sha = split_part(coalesce(classified.commit_ref,''), '/commit/', 2)
      and a.head_repository_id=1464069866 and a.head_branch='main' and a.event_name='workflow_dispatch'
      and a.required_job_results @> '[{"name":"accept-release","status":"completed","conclusion":"success"}]'::jsonb
      and a.run_status='completed'
      and a.conclusion = 'success'
    )
  else '{}'::jsonb end
from classified
on conflict (migration_key, receipt_id) do nothing;

-- Widen the legacy state constraint before reclassifying rows to PACKAGE_ACCEPTED.
-- The final v2 constraint is installed after all historical rows have been classified.
alter table public.pre_host_adoption_receipts
  drop constraint if exists pre_host_adoption_receipts_adoption_state_check;

-- Update state only; raw test_results, receipt_payload, reason, readback and deployment refs stay intact.
update public.pre_host_adoption_receipts r
set adoption_state = c.classification_state,
    verification_scope = case when c.classification_state = 'PACKAGE_ACCEPTED' then 'PACKAGE_CI' else 'HELD' end,
    runtime_invocation_ref = null,
    acceptance_evidence = c.classification_evidence
from public.pre_host_adoption_receipt_classifications c
where c.migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2'
  and c.receipt_id = r.id;

-- Package acceptance never means a host is deployed/adopted. Clear live pointers.
update public.pre_host_subscriptions h
set sync_state = case
      when exists (
        select 1 from public.pre_host_adoption_receipt_classifications c
        where c.migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2'
          and c.host_id = h.host_id and c.classification_state = 'HELD'
      ) then 'HELD'
      when exists (
        select 1 from public.pre_host_adoption_receipt_classifications c
        where c.migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2'
          and c.host_id = h.host_id and c.classification_state = 'PACKAGE_ACCEPTED'
      ) then 'PACKAGE_ACCEPTED'
      else h.sync_state end,
    current_kernel_version = null,
    current_release_id = null,
    last_adopted_at = null,
    updated_at = now()
where exists (
  select 1 from public.pre_host_adoption_receipt_classifications c
  where c.migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2'
    and c.host_id = h.host_id
);

alter table public.pre_host_adoption_receipts
  drop constraint if exists pre_host_adoption_receipts_adoption_state_check;
alter table public.pre_host_adoption_receipts
  drop constraint if exists pre_host_adoption_receipts_verification_scope_check;
alter table public.pre_host_adoption_receipts
  drop constraint if exists pre_host_adoption_receipts_package_acceptance_check;
alter table public.pre_host_adoption_receipts
  drop constraint if exists pre_host_adoption_receipts_live_runtime_verification_check;
alter table public.pre_host_adoption_receipts
  drop constraint if exists pre_host_adoption_receipts_held_scope_check;

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_adoption_state_check
  check (adoption_state in ('PENDING_ADAPTER','QUEUED_FOR_TESTS','PR_OPENED','APPROVAL_PENDING',
    'PACKAGE_ACCEPTED','ADOPTED','VERIFIED','HELD','QUARANTINED','REJECTED',
    'RETRY_PENDING','DEAD_LETTER','ROLLED_BACK','REVOKED'));

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_verification_scope_check
  check (verification_scope in ('HELD','PACKAGE_CI','LIVE_HOST_RUNTIME'));

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_package_acceptance_check
  check (
    adoption_state <> 'PACKAGE_ACCEPTED'
    or (
      verification_scope = 'PACKAGE_CI'
      and deployment_ref is null and runtime_invocation_ref is null
      and readback_version is not null and readback_digest is not null
      and jsonb_typeof(acceptance_evidence) = 'object'
      and acceptance_evidence->>'run_status' = 'completed'
      and acceptance_evidence->>'conclusion' = 'success'
      and acceptance_evidence->>'run_url' is not null
      and acceptance_evidence->>'run_url' ~ '^https://github[.]com/[^/]+/[^/]+/actions/runs/[0-9]+/?$'
      and acceptance_evidence->>'head_sha' ~ '^[a-f0-9]{40}$'
      and case when jsonb_typeof(acceptance_evidence->'normalized_test_results') = 'array'
        then jsonb_array_length(acceptance_evidence->'normalized_test_results') > 0
          and acceptance_evidence->'normalized_test_results' @> '[{"scope":"PACKAGE_CI","status":"PASS"}]'::jsonb
        else false end
    )
  );

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_live_runtime_verification_check
  check (
    adoption_state <> 'VERIFIED'
    or (
      verification_scope = 'LIVE_HOST_RUNTIME'
      and deployment_ref is not null and deployment_ref ~ '^https://[^/]+'
      and runtime_invocation_ref is not null and runtime_invocation_ref ~ '^https://[^/]+'
      and case when jsonb_typeof(test_results) = 'array'
        then jsonb_array_length(test_results) > 0
          and test_results @> '[{"scope":"LIVE_HOST_RUNTIME","status":"PASS"}]'::jsonb
        else false end
    )
  );

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_held_scope_check
  check (adoption_state <> 'HELD' or verification_scope = 'HELD');

create or replace function public.pre_enforce_host_adoption_evidence_contract()
returns trigger language plpgsql as $$
declare
  canonical_version text;
  canonical_digest text;
  canonical_state text;
  host_repository_url text;
  evidence_repository text;
  evidence_url text;
  evidence_tests jsonb;
  attestation_exists boolean;
begin
  if new.adoption_state not in ('PACKAGE_ACCEPTED','VERIFIED') then return new; end if;
  select release_version, artifact_sha256, processing_state
    into canonical_version, canonical_digest, canonical_state
  from public.pre_kernel_releases where event_id = new.event_id;

  if canonical_state is distinct from 'RELEASED'
     or new.artifact_sha256 is distinct from canonical_digest
     or new.readback_version is distinct from canonical_version
     or new.readback_digest is distinct from canonical_digest then
    raise exception 'acceptance read-back does not match canonical RELEASED artifact' using errcode = '23514';
  end if;

  if new.adoption_state = 'PACKAGE_ACCEPTED' then
    if new.verification_scope <> 'PACKAGE_CI'
       or new.deployment_ref is not null or new.runtime_invocation_ref is not null then
      raise exception 'PACKAGE_ACCEPTED cannot contain deployment/runtime claims' using errcode = '23514';
    end if;
    evidence_url := new.acceptance_evidence->>'run_url';
    evidence_repository := new.acceptance_evidence->>'repository_full_name';
    evidence_tests := new.acceptance_evidence->'normalized_test_results';
    select repository_url into host_repository_url from public.pre_host_subscriptions where host_id = new.host_id;

    if host_repository_url is null
       or evidence_repository is distinct from regexp_replace(rtrim(host_repository_url,'/'), '^https://github[.]com/','')
       or evidence_url is null
       or evidence_url !~ '^https://github[.]com/[^/]+/[^/]+/actions/runs/[0-9]+/?$' then
      raise exception 'package evidence origin does not match registered host repository' using errcode = '23514';
    end if;
    if jsonb_typeof(evidence_tests) <> 'array' or jsonb_array_length(evidence_tests) = 0
       or exists (
         select 1 from jsonb_array_elements(evidence_tests) as tests(item)
         where jsonb_typeof(tests.item) <> 'object'
           or tests.item->>'scope' is distinct from 'PACKAGE_CI'
           or tests.item->>'status' is distinct from 'PASS'
           or tests.item->>'evidence_ref' is distinct from evidence_url
       ) then
      raise exception 'PACKAGE_ACCEPTED requires every test to pass with the attested run reference'
        using errcode = '23514';
    end if;

    select exists (
      select 1 from public.pre_host_ci_run_attestations a
      where a.repository_id::text = new.acceptance_evidence->>'repository_id'
        and a.repository_full_name = evidence_repository
        and a.run_url = evidence_url
        and a.workflow_path = new.acceptance_evidence->>'workflow_path'
        and a.run_id::text = new.acceptance_evidence->>'run_id'
        and a.head_sha = new.acceptance_evidence->>'head_sha'
        and a.head_repository_id::text=new.acceptance_evidence->>'head_repository_id'
        and a.head_branch=new.acceptance_evidence->>'head_branch'
        and a.event_name=new.acceptance_evidence->>'event_name'
        and a.required_job_results=new.acceptance_evidence->'required_job_results'
        and a.run_status='completed' and a.conclusion='success'
    ) into attestation_exists;
    if not attestation_exists then
      raise exception 'package evidence has no independently API-verified GitHub Actions run attestation'
        using errcode = '23514';
    end if;
  else
    if new.verification_scope <> 'LIVE_HOST_RUNTIME'
       or new.deployment_ref is null or new.deployment_ref !~ '^https://[^/]+'
       or new.runtime_invocation_ref is null or new.runtime_invocation_ref !~ '^https://[^/]+' then
      raise exception 'VERIFIED requires live deployment and runtime invocation references' using errcode = '23514';
    end if;
    if jsonb_typeof(new.test_results) <> 'array' or jsonb_array_length(new.test_results) = 0
       or not exists (
         select 1 from jsonb_array_elements(new.test_results) as tests(item)
         where tests.item->>'scope' = 'LIVE_HOST_RUNTIME'
           and tests.item->>'status' = 'PASS'
           and tests.item->>'evidence_ref' ~ '^https://[^/]+'
       )
       or exists (
         select 1 from jsonb_array_elements(new.test_results) as tests(item)
         where jsonb_typeof(tests.item) <> 'object'
           or tests.item->>'status' is distinct from 'PASS'
           or coalesce(tests.item->>'evidence_ref','') !~ '^https://[^/]+'
       ) then
      raise exception 'VERIFIED requires all PASS tests and HTTPS LIVE_HOST_RUNTIME evidence'
        using errcode = '23514';
    end if;
  end if;
  return new;
end;
$$;

drop trigger if exists pre_host_adoption_evidence_contract_trg on public.pre_host_adoption_receipts;
create trigger pre_host_adoption_evidence_contract_trg
before insert or update of adoption_state, verification_scope, artifact_sha256,
  readback_version, readback_digest, deployment_ref, runtime_invocation_ref,
  acceptance_evidence, test_results, event_id, host_id
on public.pre_host_adoption_receipts for each row
execute function public.pre_enforce_host_adoption_evidence_contract();

create table if not exists public.pre_host_adoption_migration_audit (
  migration_key text primary key,
  preflight_snapshot jsonb not null,
  postflight_snapshot jsonb not null,
  recorded_at timestamptz not null default now()
);
alter table public.pre_host_adoption_migration_audit enable row level security;
revoke all on table public.pre_host_adoption_migration_audit from anon, authenticated;
revoke update, delete on table public.pre_host_adoption_migration_audit from service_role;
grant select, insert on table public.pre_host_adoption_migration_audit to service_role;

insert into public.pre_host_adoption_migration_audit (migration_key, preflight_snapshot, postflight_snapshot)
values (
  '20261128210000_pre_rpeds_package_runtime_acceptance_v2',
  jsonb_build_object(
    'legacy_receipts_snapshotted', (select count(*) from public.pre_host_adoption_receipt_classifications where migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2'),
    'readback_version_matches', (select count(*) from public.pre_host_adoption_receipt_classifications where migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2' and readback_version_matches),
    'readback_digest_matches', (select count(*) from public.pre_host_adoption_receipt_classifications where migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2' and readback_digest_matches),
    'all_tests_pass', (select count(*) from public.pre_host_adoption_receipt_classifications where migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2' and all_tests_pass),
    'evidence_origins_match', (select count(*) from public.pre_host_adoption_receipt_classifications where migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2' and evidence_refs_have_github_run_origin),
    'trusted_run_attestations_match', (select count(*) from public.pre_host_adoption_receipt_classifications where migration_key = '20261128210000_pre_rpeds_package_runtime_acceptance_v2' and trusted_run_attestation_matches)
  ),
  jsonb_build_object(
    'verified_receipts_after', (select count(*) from public.pre_host_adoption_receipts where adoption_state = 'VERIFIED'),
    'package_accepted_receipts_after', (select count(*) from public.pre_host_adoption_receipts where adoption_state = 'PACKAGE_ACCEPTED'),
    'held_receipts_after', (select count(*) from public.pre_host_adoption_receipts where adoption_state = 'HELD'),
    'verified_hosts_after', (select count(*) from public.pre_host_subscriptions where sync_state = 'VERIFIED'),
    'hosts_with_package_only_state_after', (select count(*) from public.pre_host_subscriptions where sync_state = 'PACKAGE_ACCEPTED'),
    'live_adoption_pointers_after', (select count(*) from public.pre_host_subscriptions where current_release_id is not null and last_adopted_at is not null)
  )
)
on conflict (migration_key) do nothing;

comment on column public.pre_host_adoption_receipts.verification_scope is
  'HELD is default; PACKAGE_CI is package/source acceptance only; LIVE_HOST_RUNTIME is required for VERIFIED.';
comment on column public.pre_host_adoption_receipts.runtime_invocation_ref is
  'HTTPS reference to a live invocation observed in the named host runtime. Required for VERIFIED.';
comment on column public.pre_host_adoption_receipts.acceptance_evidence is
  'API-verified GitHub Actions provenance plus normalized test evidence; raw legacy test_results remain unchanged.';
