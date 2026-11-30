-- Separate package/CI acceptance from live host runtime verification.
-- Legacy VERIFIED receipts without deployment + invocation evidence are conservatively
-- reclassified as PACKAGE_ACCEPTED. No production row changes occur until this migration runs.

alter table public.pre_host_adoption_receipts
  add column if not exists runtime_invocation_ref text,
  add column if not exists verification_scope text not null default 'PACKAGE_CI';

alter table public.pre_host_adoption_receipts
  drop constraint if exists pre_host_adoption_receipts_adoption_state_check;

with legacy_receipts as (
  select
    id,
    case
      when jsonb_typeof(test_results) = 'array' then
        jsonb_array_length(test_results) > 0
        and not exists (
          select 1
          from jsonb_array_elements(test_results) as items(item)
          where item->>'status' is distinct from 'PASS'
        )
      else false
    end as package_ci_passed
  from public.pre_host_adoption_receipts
  where adoption_state = 'VERIFIED'
    and (
      deployment_ref is null
      or runtime_invocation_ref is null
      or not (test_results @> '[{"scope":"LIVE_HOST_RUNTIME","status":"PASS"}]'::jsonb)
    )
)
update public.pre_host_adoption_receipts as receipt
set adoption_state = case when legacy.package_ci_passed then 'PACKAGE_ACCEPTED' else 'HELD' end,
    verification_scope = 'PACKAGE_CI',
    test_results = case
      when jsonb_typeof(receipt.test_results) = 'array' then (
        select coalesce(
          jsonb_agg(
            case
              when jsonb_typeof(item) = 'object' then item || jsonb_build_object('scope', 'PACKAGE_CI')
              else item
            end
          ),
          '[]'::jsonb
        )
        from jsonb_array_elements(receipt.test_results) as tests(item)
      )
      else '[]'::jsonb
    end,
    reason = concat_ws(
      ' ',
      nullif(receipt.reason, ''),
      case when legacy.package_ci_passed
        then 'Reclassified from legacy VERIFIED to PACKAGE_ACCEPTED because deployment and live runtime invocation evidence are absent.'
        else 'Reclassified from legacy VERIFIED to HELD because deployment/runtime evidence is absent and package CI evidence is incomplete or failing.'
      end
    ),
    receipt_payload = coalesce(receipt.receipt_payload, '{}'::jsonb) || jsonb_build_object(
      'acceptance_scope', 'PACKAGE_CI',
      'adoption_state', case when legacy.package_ci_passed then 'PACKAGE_ACCEPTED' else 'HELD' end,
      'verification_scope', 'PACKAGE_CI',
      'legacy_state_reclassified_from', 'VERIFIED',
      'runtime_verification_claim', false
    )
from legacy_receipts as legacy
where receipt.id = legacy.id;

update public.pre_host_subscriptions as host
set sync_state = (
      select receipt.adoption_state
      from public.pre_host_adoption_receipts as receipt
      join public.pre_kernel_releases as release on release.event_id = receipt.event_id
      where receipt.host_id = host.host_id
        and receipt.receipt_payload->>'legacy_state_reclassified_from' = 'VERIFIED'
        and receipt.verification_scope = 'PACKAGE_CI'
        and release.release_id = host.current_release_id
      order by receipt.observed_at desc
      limit 1
    ),
    current_kernel_version = null,
    current_release_id = null,
    last_adopted_at = null,
    updated_at = now()
where host.sync_state = 'VERIFIED'
  and exists (
    select 1
    from public.pre_host_adoption_receipts as receipt
    join public.pre_kernel_releases as release
      on release.event_id = receipt.event_id
    where receipt.host_id = host.host_id
      and receipt.receipt_payload->>'legacy_state_reclassified_from' = 'VERIFIED'
      and release.release_id = host.current_release_id
      and receipt.verification_scope = 'PACKAGE_CI'
  );

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_adoption_state_check
  check (adoption_state in (
    'PENDING_ADAPTER','QUEUED_FOR_TESTS','PR_OPENED','APPROVAL_PENDING',
    'PACKAGE_ACCEPTED','ADOPTED','VERIFIED','HELD','QUARANTINED','REJECTED',
    'RETRY_PENDING','DEAD_LETTER','ROLLED_BACK','REVOKED'
  ));

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_package_acceptance_check
  check (
    adoption_state <> 'PACKAGE_ACCEPTED'
    or (
      verification_scope = 'PACKAGE_CI'
      and test_results @> '[{"scope":"PACKAGE_CI","status":"PASS"}]'::jsonb
    )
  );

alter table public.pre_host_adoption_receipts
  add constraint pre_host_adoption_receipts_live_runtime_verification_check
  check (
    adoption_state <> 'VERIFIED'
    or (
      verification_scope = 'LIVE_HOST_RUNTIME'
      and deployment_ref is not null
      and deployment_ref ~ '^https://[^/]+'
      and runtime_invocation_ref is not null
      and runtime_invocation_ref ~ '^https://[^/]+'
      and test_results @> '[{"scope":"LIVE_HOST_RUNTIME","status":"PASS"}]'::jsonb
    )
  );

comment on column public.pre_host_adoption_receipts.verification_scope is
  'PACKAGE_CI is package/source acceptance only; LIVE_HOST_RUNTIME requires deployment and runtime invocation evidence.';
comment on column public.pre_host_adoption_receipts.runtime_invocation_ref is
  'Immutable reference to a live invocation observed in the named host runtime. Required for VERIFIED.';
