-- Runtime signed-attestation gate. No runtime key is enrolled by this migration.
create table if not exists public.pre_host_runtime_signing_keys(
 host_id text not null references public.pre_host_subscriptions(host_id) on delete restrict,
 key_id text not null,runtime_identity text not null,public_jwk jsonb not null,
 status text not null default 'ACTIVE' check(status in('ACTIVE','REVOKED')),
 valid_from timestamptz not null default now(),valid_until timestamptz,created_at timestamptz not null default now(),
 primary key(host_id,key_id),
 check(public_jwk->>'kty'='OKP' and public_jwk->>'crv'='Ed25519' and public_jwk?'x' and not(public_jwk?'d')),
 check(valid_until is null or valid_until>valid_from)
);
create table if not exists public.pre_host_runtime_attestations(
 attestation_id text not null unique,host_id text not null,event_id text not null,release_id text not null,
 artifact_sha256 text not null check(artifact_sha256~'^[a-f0-9]{64}$'),key_id text not null,nonce text not null,
 runtime_identity text not null,deployment_ref text not null check(deployment_ref~'^https://[^/]+'),
 runtime_invocation_ref text not null check(runtime_invocation_ref~'^https://[^/]+'),invocation_id text not null,
 issued_at timestamptz not null,payload_sha256 text not null check(payload_sha256~'^[a-f0-9]{64}$'),
 signature text not null,verified_at timestamptz not null default now(),
 primary key(host_id,attestation_id),unique(host_id,nonce),unique(host_id,invocation_id),
 foreign key(host_id,key_id) references public.pre_host_runtime_signing_keys(host_id,key_id)
);
alter table public.pre_host_runtime_signing_keys enable row level security;
alter table public.pre_host_runtime_attestations enable row level security;
revoke all on table public.pre_host_runtime_signing_keys from anon,authenticated;
revoke all on table public.pre_host_runtime_attestations from anon,authenticated;
revoke delete on table public.pre_host_runtime_signing_keys from service_role;
revoke update,delete on table public.pre_host_runtime_attestations from service_role;
grant select,insert,update on table public.pre_host_runtime_signing_keys to service_role;
grant select,insert on table public.pre_host_runtime_attestations to service_role;

create or replace function public.pre_protect_runtime_signing_key()
returns trigger language plpgsql as $$
begin
 if tg_op='DELETE' then raise exception 'runtime keys are immutable; revoke instead' using errcode='23514'; end if;
 if new.host_id is distinct from old.host_id or new.key_id is distinct from old.key_id
  or new.runtime_identity is distinct from old.runtime_identity or new.public_jwk is distinct from old.public_jwk
  or new.valid_from is distinct from old.valid_from or new.valid_until is distinct from old.valid_until
  or old.status<>'ACTIVE' or new.status<>'REVOKED' then
  raise exception 'only ACTIVE to REVOKED runtime-key transition is permitted' using errcode='23514';
 end if;
 return new;
end;
$$;
create trigger pre_protect_runtime_signing_key_trg before update or delete on public.pre_host_runtime_signing_keys
for each row execute function public.pre_protect_runtime_signing_key();

create or replace function public.pre_require_signed_runtime_attestation()
returns trigger language plpgsql as $$
declare canonical_release_id text; proof_exists boolean;
begin
 if new.adoption_state<>'VERIFIED' then return new; end if;
 if new.verification_scope<>'LIVE_HOST_RUNTIME'
  or new.acceptance_evidence->>'runtime_attestation_verified' is distinct from 'true'
  or coalesce(new.acceptance_evidence->>'runtime_attestation_id','')=''
  or coalesce(new.acceptance_evidence->>'runtime_attestation_payload_sha256','') !~ '^[a-f0-9]{64}$' then
  raise exception 'VERIFIED requires a server-verified signed runtime attestation' using errcode='23514';
 end if;
 select release_id into canonical_release_id from public.pre_kernel_releases
  where event_id=new.event_id and processing_state='RELEASED';
 select exists(select 1 from public.pre_host_runtime_attestations a
  where a.attestation_id=new.acceptance_evidence->>'runtime_attestation_id'
   and a.host_id=new.host_id and a.event_id=new.event_id and a.release_id=canonical_release_id
   and a.artifact_sha256=new.artifact_sha256 and a.deployment_ref=new.deployment_ref
   and a.runtime_invocation_ref=new.runtime_invocation_ref
   and a.payload_sha256=new.acceptance_evidence->>'runtime_attestation_payload_sha256'
   and a.key_id=new.acceptance_evidence->>'runtime_key_id'
   and a.runtime_identity=new.acceptance_evidence->>'runtime_identity') into proof_exists;
 if not proof_exists then raise exception 'VERIFIED receipt has no matching signed runtime proof row' using errcode='23514'; end if;
 if jsonb_typeof(new.test_results)<>'array' or not exists(select 1 from jsonb_array_elements(new.test_results) t(item)
  where t.item->>'scope'='LIVE_HOST_RUNTIME' and t.item->>'status'='PASS'
   and t.item->>'evidence_ref'=new.runtime_invocation_ref) then
  raise exception 'runtime test is not bound to signed invocation' using errcode='23514';
 end if;
 return new;
end;
$$;
create trigger pre_host_signed_runtime_attestation_trg before insert or update of adoption_state,verification_scope,
 acceptance_evidence,artifact_sha256,deployment_ref,runtime_invocation_ref,test_results,event_id,host_id
on public.pre_host_adoption_receipts for each row execute function public.pre_require_signed_runtime_attestation();
