do $$
declare r record;
begin
 select * into r from public.pre_host_adoption_receipts
 where id='00000000-0000-0000-0000-000000000065';
 if r.adoption_state<>'PACKAGE_ACCEPTED' or r.verification_scope<>'PACKAGE_CI' then
  raise exception 'historical receipt was not classified as PACKAGE_ACCEPTED';
 end if;
 if r.receipt_payload<>'{"historical":"preserve-exactly","attempt":1}'::jsonb
    or r.test_results->0->>'status'<>'PASS' then
  raise exception 'raw historical receipt evidence changed';
 end if;
 if (select count(*) from public.pre_host_ci_run_attestations
      where run_id=46037511347 and head_branch='main' and event_name='workflow_dispatch'
        and required_job_results @> '[{"name":"accept-release","status":"completed","conclusion":"success"}]'::jsonb)<>1 then
  raise exception 'pinned CI run/job attestation missing';
 end if;
 if (select count(*) from public.pre_host_ci_workflow_policies
      where host_id='asfree-rpeds' and enabled and repository_id=1464069866 and branch='main')<>1 then
  raise exception 'host-specific CI policy missing';
 end if;
end $$;
