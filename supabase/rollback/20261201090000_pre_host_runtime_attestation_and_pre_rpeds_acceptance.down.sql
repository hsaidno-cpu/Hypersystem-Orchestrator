-- V3 deactivation first; retain runtime key and attestation rows for audit.
begin;
update public.pre_host_runtime_signing_keys set status='REVOKED' where status='ACTIVE';
drop trigger if exists pre_host_signed_runtime_attestation_trg on public.pre_host_adoption_receipts;
drop function if exists public.pre_require_signed_runtime_attestation();
commit;

-- V2 operational rollback. Immutable classification, run-provenance and audit ledgers stay.
begin;
drop trigger if exists pre_host_adoption_evidence_contract_trg on public.pre_host_adoption_receipts;
drop function if exists public.pre_enforce_host_adoption_evidence_contract();
alter table public.pre_host_adoption_receipts
 drop constraint if exists pre_host_adoption_receipts_adoption_state_check,
 drop constraint if exists pre_host_adoption_receipts_verification_scope_check,
 drop constraint if exists pre_host_adoption_receipts_package_acceptance_check,
 drop constraint if exists pre_host_adoption_receipts_live_runtime_verification_check,
 drop constraint if exists pre_host_adoption_receipts_held_scope_check;
update public.pre_host_adoption_receipts r set
 adoption_state=c.original_adoption_state,deployment_ref=c.original_deployment_ref,
 readback_version=c.original_readback_version,readback_digest=c.original_readback_digest,
 artifact_sha256=c.original_artifact_sha256,test_results=c.original_test_results,
 receipt_payload=c.original_receipt_payload,reason=c.original_reason
from public.pre_host_adoption_receipt_classifications c
where c.migration_key='20261128210000_pre_rpeds_package_runtime_acceptance_v2' and c.receipt_id=r.id;
update public.pre_host_subscriptions h set sync_state=c.original_host_sync_state,
 current_kernel_version=c.original_host_current_kernel_version,current_release_id=c.original_host_current_release_id,
 last_adopted_at=c.original_host_last_adopted_at
from public.pre_host_adoption_receipt_classifications c
where c.migration_key='20261128210000_pre_rpeds_package_runtime_acceptance_v2' and c.host_id=h.host_id;
update public.pre_host_ci_workflow_policies set enabled=false;
alter table public.pre_host_adoption_migration_audit add column if not exists rollback_snapshot jsonb,add column if not exists rolled_back_at timestamptz;
update public.pre_host_adoption_migration_audit set rollback_snapshot=jsonb_build_object(
 'receipt_snapshots',(select count(*) from public.pre_host_adoption_receipt_classifications where migration_key='20261128210000_pre_rpeds_package_runtime_acceptance_v2'),
 'restored_verified_receipts',(select count(*) from public.pre_host_adoption_receipts where adoption_state='VERIFIED'),
 'retained_runtime_keys',(select count(*) from public.pre_host_runtime_signing_keys),
 'retained_runtime_attestations',(select count(*) from public.pre_host_runtime_attestations)),rolled_back_at=now()
where migration_key='20261128210000_pre_rpeds_package_runtime_acceptance_v2';
alter table public.pre_host_adoption_receipts drop column if exists runtime_invocation_ref,
 drop column if exists verification_scope,drop column if exists acceptance_evidence;
alter table public.pre_host_adoption_receipts add constraint pre_host_adoption_receipts_adoption_state_check
 check(adoption_state in('PENDING_ADAPTER','QUEUED_FOR_TESTS','PR_OPENED','APPROVAL_PENDING','ADOPTED',
 'VERIFIED','HELD','QUARANTINED','REJECTED','RETRY_PENDING','DEAD_LETTER','ROLLED_BACK','REVOKED'));
commit;
