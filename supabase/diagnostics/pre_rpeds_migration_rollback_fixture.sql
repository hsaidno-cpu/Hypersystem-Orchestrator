-- CI fixture only; never apply against production.
create extension if not exists pgcrypto;
do $$ begin
 if not exists(select 1 from pg_roles where rolname='anon') then create role anon nologin; end if;
 if not exists(select 1 from pg_roles where rolname='authenticated') then create role authenticated nologin; end if;
 if not exists(select 1 from pg_roles where rolname='service_role') then create role service_role nologin; end if;
end $$;
create table public.pre_host_subscriptions(host_id text primary key,repository_url text,enabled boolean default true,sync_state text,
 current_kernel_version text,current_release_id text,last_adopted_at timestamptz,updated_at timestamptz default now());
create table public.pre_kernel_releases(event_id text primary key,release_version text,release_id text,artifact_sha256 text,processing_state text);
create table public.pre_host_adoption_receipts(id uuid primary key default gen_random_uuid(),event_id text not null,host_id text not null,
 adoption_state text not null constraint pre_host_adoption_receipts_adoption_state_check check(adoption_state in
 ('PENDING_ADAPTER','QUEUED_FOR_TESTS','PR_OPENED','APPROVAL_PENDING','ADOPTED','VERIFIED','HELD','QUARANTINED','REJECTED','RETRY_PENDING','DEAD_LETTER','ROLLED_BACK','REVOKED')),
 deployment_ref text,readback_version text,readback_digest text,artifact_sha256 text not null,test_results jsonb default '[]'::jsonb,
 receipt_payload jsonb default '{}'::jsonb,reason text,commit_ref text,adapter_disposition text,adapter_version text,
 policy_refs jsonb default '[]'::jsonb,approval_refs jsonb default '[]'::jsonb,pull_request_ref text,rollback_ref text,
 residual_risks jsonb default '[]'::jsonb,observed_at timestamptz default now());
insert into public.pre_host_subscriptions values('asfree-rpeds','https://github.com/hsaidno-cpu/A.S.F.R.E.E',true,'VERIFIED',
 '0.1.6','pre-release-46036232357','2026-11-27T17:00:00Z',now());
insert into public.pre_kernel_releases values('pre-release-46036232357','0.1.6','pre-release-46036232357','1710d59089480ca5f1a54be0c243abdd33dd5425965553c76ffecdf037a4317c','RELEASED');
insert into public.pre_host_adoption_receipts(id,event_id,host_id,adoption_state,deployment_ref,readback_version,readback_digest,artifact_sha256,
 test_results,receipt_payload,reason,commit_ref) values('00000000-0000-0000-0000-000000000065','pre-release-46036232357','asfree-rpeds',
 'VERIFIED',null,'0.1.6','1710d59089480ca5f1a54be0c243abdd33dd5425965553c76ffecdf037a4317c','1710d59089480ca5f1a54be0c243abdd33dd5425965553c76ffecdf037a4317c',
 '[{"status":"PASS","evidence_ref":"https://github.com/hsaidno-cpu/A.S.F.R.E.E/actions/runs/46037511347"}]'::jsonb,
 '{"historical":"preserve-exactly","attempt":1}'::jsonb,'legacy runtime label awaiting classification',
 'https://github.com/hsaidno-cpu/A.S.F.R.E.E/commit/e71d367a0ba837ae5eeaed0323d58ca70c4bcdb0');
