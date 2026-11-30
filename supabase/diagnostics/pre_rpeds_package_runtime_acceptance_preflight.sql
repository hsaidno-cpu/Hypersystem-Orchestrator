-- READ-ONLY preflight for migration 20261128210000_pre_rpeds_package_runtime_acceptance_v2.
-- This runs against the current schema before runtime_invocation_ref/verification_scope exist.

with legacy as (
  select
    r.event_id, r.host_id, r.adoption_state, r.deployment_ref,
    r.readback_version, r.readback_digest, r.artifact_sha256, r.test_results,
    k.release_version, k.release_id, k.artifact_sha256 as canonical_artifact_sha256,
    k.processing_state as canonical_release_state,
    h.repository_url, h.enabled, h.sync_state,
    h.current_kernel_version, h.current_release_id, h.last_adopted_at,
    (r.readback_version is not null and r.readback_version is not distinct from k.release_version)
      as readback_version_matches,
    (r.readback_digest is not null and r.readback_digest is not distinct from k.artifact_sha256
      and r.artifact_sha256 is not distinct from k.artifact_sha256) as readback_digest_matches,
    case when jsonb_typeof(r.test_results) = 'array' then
      jsonb_array_length(r.test_results) > 0
      and not exists (
        select 1 from jsonb_array_elements(r.test_results) as t(item)
        where jsonb_typeof(t.item) <> 'object' or t.item->>'status' is distinct from 'PASS'
      )
      else false end as all_tests_pass,
    case when jsonb_typeof(r.test_results) = 'array' then
      jsonb_array_length(r.test_results) > 0 and h.repository_url is not null
      and not exists (
        select 1 from jsonb_array_elements(r.test_results) as t(item)
        where coalesce(t.item->>'evidence_ref','') !~ '^https://github[.]com/[^/]+/[^/]+/actions/runs/[0-9]+/?$'
          or split_part(regexp_replace(t.item->>'evidence_ref','^https://github[.]com/',''),'/actions/runs/',1)
             <> regexp_replace(rtrim(h.repository_url,'/'),'^https://github[.]com/','')
      )
      else false end as evidence_refs_match_host_repo,
    case when jsonb_typeof(r.test_results) = 'array' then
      jsonb_array_length(r.test_results) > 0
      and (select count(distinct t.item->>'evidence_ref') from jsonb_array_elements(r.test_results) as t(item)) = 1
      and exists (
        select 1 from public.pre_host_ci_run_attestations a
        where a.repository_full_name = regexp_replace(rtrim(h.repository_url,'/'),'^https://github[.]com/','')
          and a.run_url = (
            select t.item->>'evidence_ref' from jsonb_array_elements(r.test_results) as t(item) limit 1
          )
          and a.run_status='completed' and a.conclusion='success'
      )
      else false end as trusted_run_attestation_matches,
    case when jsonb_typeof(r.test_results) = 'array'
      then jsonb_array_length(r.test_results)
      else 0 end as test_count
  from public.pre_host_adoption_receipts r
  left join public.pre_host_subscriptions h on h.host_id=r.host_id
  left join public.pre_kernel_releases k on k.event_id=r.event_id
  where r.adoption_state='VERIFIED'
)
select
  count(*) as legacy_verified_receipts,
  count(*) filter (where canonical_release_state='RELEASED') as canonical_release_released,
  count(*) filter (where readback_version_matches) as readback_version_matches,
  count(*) filter (where readback_digest_matches) as readback_digest_matches,
  count(*) filter (where all_tests_pass) as all_tests_pass,
  count(*) filter (where evidence_refs_match_host_repo) as evidence_refs_match_registered_repo,
  count(*) filter (where trusted_run_attestation_matches) as trusted_run_attestation_matches,
  count(*) filter (where deployment_ref is not null) as deployment_refs_present,
  count(*) filter (where enabled is not true) as hosts_disabled_or_missing,
  jsonb_agg(jsonb_build_object(
    'event_id',event_id,'host_id',host_id,'canonical_release_state',canonical_release_state,
    'readback_version_matches',readback_version_matches,
    'readback_digest_matches',readback_digest_matches,
    'all_tests_pass',all_tests_pass,
    'evidence_refs_match_host_repo',evidence_refs_match_host_repo,
    'trusted_run_attestation_matches',trusted_run_attestation_matches,
    'deployment_ref_present',deployment_ref is not null,'test_count',test_count,
    'host_sync_state',sync_state
  )) as receipt_diagnostics
from legacy;
