\if :{?phase}
\if :phase = before
do $$ declare r record; begin
 select * into r from public.pre_host_adoption_receipts where id='00000000-0000-0000-0000-000000000065';
 if r.adoption_state<>'PACKAGE_ACCEPTED' or r.verification_scope<>'PACKAGE_CI' then raise exception 'not PACKAGE_ACCEPTED'; end if;
 if r.receipt_payload<>'{"historical":"preserve-exactly","attempt":1}'::jsonb or r.test_results->0->>'status'<>'PASS' then raise exception 'history mutated'; end if;
 if (select count(*) from public.pre_host_ci_run_attestations where run_id=46037511347 and head_branch='main'
  and event_name='workflow_dispatch' and required_job_results @> '[{"name":"accept-release","status":"completed","conclusion":"success"}]'::jsonb)<>1 then raise exception 'CI attestation missing'; end if;
end $$;
\else
do $$ declare r record; h record; begin
 select * into r from public.pre_host_adoption_receipts where id='00000000-0000-0000-0000-000000000065';
 select * into h from public.pre_host_subscriptions where host_id='asfree-rpeds';
 if r.adoption_state<>'VERIFIED' or r.readback_version<>'0.1.6' or r.readback_digest<>'1710d59089480ca5f1a54be0c243abdd33dd5425965553c76ffecdf037a4317c' or r.artifact_sha256<>'1710d59089480ca5f1a54be0c243abdd33dd5425965553c76ffecdf037a4317c'
  or r.reason<>'legacy runtime label awaiting classification' or r.receipt_payload<>'{"historical":"preserve-exactly","attempt":1}'::jsonb
  or r.test_results->0->>'status'<>'PASS' or r.deployment_ref is not null then raise exception 'receipt rollback mismatch'; end if;
 if h.sync_state<>'VERIFIED' or h.current_kernel_version<>'0.1.6' or h.current_release_id<>'pre-release-46036232357'
  or h.last_adopted_at<>'2026-11-27T17:00:00Z'::timestamptz then raise exception 'host rollback mismatch'; end if;
 if to_regclass('public.pre_host_adoption_receipt_classifications') is null or to_regclass('public.pre_host_ci_run_attestations') is null
  or to_regclass('public.pre_host_ci_workflow_policies') is null or to_regclass('public.pre_host_adoption_migration_audit') is null
  or to_regclass('public.pre_host_runtime_signing_keys') is null or to_regclass('public.pre_host_runtime_attestations') is null then raise exception 'audit evidence deleted'; end if;
 if (select count(*) from public.pre_host_ci_workflow_policies where enabled)<>0
  or (select count(*) from public.pre_host_runtime_signing_keys where status='ACTIVE')<>0
  or (select rolled_back_at is null from public.pre_host_adoption_migration_audit where migration_key='20261128210000_pre_rpeds_package_runtime_acceptance_v2')
 then raise exception 'rollback audit/key-revocation check failed'; end if;
 if exists(select 1 from information_schema.columns where table_schema='public' and table_name='pre_host_adoption_receipts'
  and column_name in('runtime_invocation_ref','verification_scope','acceptance_evidence')) then raise exception 'V2 operational columns remain'; end if;
end $$;
\endif
\else
\echo 'pass --set=phase=before or --set=phase=after'
\endif
