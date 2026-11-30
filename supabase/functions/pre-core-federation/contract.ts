export function parseTargetHostIds(value: unknown): string[] | null {
  if (!Array.isArray(value) || value.length === 0) return null;
  const ids: string[] = [];
  const seen = new Set<string>();
  for (const candidate of value) {
    if (typeof candidate !== "string") return null;
    const id = candidate.trim();
    if (!id || seen.has(id)) return null;
    seen.add(id);
    ids.push(id);
  }
  return ids;
}

export function isReleaseTarget(targetHostIds: unknown, hostId: unknown): boolean {
  const targets = parseTargetHostIds(targetHostIds);
  return targets !== null && typeof hostId === "string" && targets.includes(hostId);
}

export function selectReleaseTargetHosts<T extends { host_id: string }>(
  hosts: readonly T[],
  targetHostIds: unknown,
): T[] {
  const targets = parseTargetHostIds(targetHostIds);
  if (!targets) return [];
  const targetSet = new Set(targets);
  return hosts.filter((host) => targetSet.has(host.host_id));
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return !!value && typeof value === "object" && !Array.isArray(value);
}

function isHttpsEvidenceRef(value: unknown): value is string {
  if (typeof value !== "string" || !value.trim()) return false;
  try {
    const url = new URL(value);
    return url.protocol === "https:" && Boolean(url.hostname) && !url.username && !url.password;
  } catch {
    return false;
  }
}

export function hasPackageAcceptanceEvidence(value: unknown): boolean {
  if (!isRecord(value) || value.deployment_ref != null || value.runtime_invocation_ref != null) return false;
  if (!Array.isArray(value.test_results) || value.test_results.length === 0) return false;
  const evidence = value.acceptance_evidence;
  if (!isRecord(evidence) ||
      typeof evidence.repository_full_name !== "string" ||
      typeof evidence.workflow_path !== "string" ||
      (typeof evidence.run_id !== "string" && typeof evidence.run_id !== "number") ||
      typeof evidence.head_sha !== "string" ||
      !/^[a-f0-9]{40}$/i.test(evidence.head_sha) ||
      evidence.run_status !== "completed" ||
      evidence.conclusion !== "success" ||
      !isHttpsEvidenceRef(evidence.run_url)) return false;
  const expectedRunUrl = "https://github.com/" + evidence.repository_full_name + "/actions/runs/" + evidence.run_id;
  if (evidence.run_url !== expectedRunUrl) return false;
  if (!/^\.github\/workflows\/[A-Za-z0-9_.-]+\.ya?ml$/.test(evidence.workflow_path)) return false;
  return value.test_results.every((test) =>
    isRecord(test) &&
    test.scope === "PACKAGE_CI" &&
    test.status === "PASS" &&
    test.evidence_ref === evidence.run_url &&
    isHttpsEvidenceRef(test.evidence_ref)
  );
}

export function validateGitHubActionsProvenance(
  evidence: unknown, policy: unknown, run: unknown, jobs: unknown, testResults: unknown,
): Record<string, unknown> | null {
  if (!isRecord(evidence) || !isRecord(policy) || !isRecord(run) ||
      !Array.isArray(jobs) || !Array.isArray(testResults) || policy.enabled !== true) return null;
  const repositoryId=Number(policy.repository_id), repository=String(policy.repository_full_name??"");
  const workflowPath=String(policy.workflow_path??""), branch=String(policy.branch??"");
  const allowedEvents=Array.isArray(policy.allowed_events)?policy.allowed_events.filter((v):v is string=>typeof v==="string"):[];
  const requiredJobs=Array.isArray(policy.required_job_names)?policy.required_job_names.filter((v):v is string=>typeof v==="string"):[];
  const runId=String(evidence.run_id??""), headSha=String(evidence.head_sha??"").toLowerCase();
  const runUrl=String(evidence.run_url??""), expectedUrl=`https://github.com/${repository}/actions/runs/${runId}`;
  if(!Number.isSafeInteger(repositoryId)||repositoryId<=0||!/^[^/]+\/[^/]+$/.test(repository)||
     !/^\.github\/workflows\/[A-Za-z0-9_.-]+\.ya?ml$/.test(workflowPath)||
     !/^[A-Za-z0-9._/-]+$/.test(branch)||!allowedEvents.length||!requiredJobs.length||
     new Set(requiredJobs).size!==requiredJobs.length||!/^[0-9]+$/.test(runId)||
     !/^[a-f0-9]{40}$/.test(headSha)||runUrl!==expectedUrl||
     evidence.repository_full_name!==repository||evidence.workflow_path!==workflowPath) return null;
  const repo=isRecord(run.repository)?run.repository:{}, headRepo=isRecord(run.head_repository)?run.head_repository:{};
  if(Number(repo.id)!==repositoryId||Number(headRepo.id)!==repositoryId||
     repo.full_name!==repository||headRepo.full_name!==repository||run.path!==workflowPath||
     run.head_branch!==branch||!allowedEvents.includes(String(run.event??""))||
     String(run.id??"")!==runId||run.html_url!==runUrl||
     String(run.head_sha??"").toLowerCase()!==headSha||
     run.status!=="completed"||run.conclusion!=="success") return null;
  if(!testResults.length||testResults.some(t=>!isRecord(t)||t.scope!=="PACKAGE_CI"||
     t.status!=="PASS"||t.evidence_ref!==runUrl)) return null;
  const normalizedJobs:Record<string,unknown>[]=[];
  for(const name of requiredJobs){
    const match=jobs.find(j=>isRecord(j)&&j.name===name&&j.status==="completed"&&j.conclusion==="success");
    if(!match||!isRecord(match)) return null;
    normalizedJobs.push({name,job_id:match.id??null,status:"completed",conclusion:"success"});
  }
  return {
    repository_id:repositoryId,repository_full_name:repository,head_repository_id:repositoryId,
    workflow_path:workflowPath,branch,head_branch:String(run.head_branch),event_name:String(run.event),
    run_id:Number(runId),run_url:runUrl,head_sha:headSha,run_status:"completed",conclusion:"success",
    required_job_results:normalizedJobs,verification_source:"GITHUB_ACTIONS_RUN_AND_JOBS_API",
    verified_at:new Date().toISOString(),
  };
}

export function hasLiveRuntimeEvidence(value: unknown): boolean {
  if (!isRecord(value)) return false;
  const proof = isRecord(value.acceptance_evidence) ? value.acceptance_evidence : null;
  if (!proof || proof.runtime_attestation_verified !== true ||
      typeof proof.runtime_attestation_id !== "string" ||
      !/^[a-f0-9]{64}$/.test(String(proof.runtime_attestation_payload_sha256 ?? ""))) return false;
  if (!isHttpsEvidenceRef(value.deployment_ref) || !isHttpsEvidenceRef(value.runtime_invocation_ref)) return false;
  if (!Array.isArray(value.test_results) || value.test_results.length === 0) return false;
  if (value.test_results.some((test) => !isRecord(test) || test.status !== "PASS")) return false;
  return value.test_results.some((test) =>
    isRecord(test) && test.scope === "LIVE_HOST_RUNTIME" && test.status === "PASS" &&
    test.evidence_ref === value.runtime_invocation_ref && isHttpsEvidenceRef(test.evidence_ref)
  );
}


/** HTTP status oracle for the host/release authorization contract. */
export function hostReleaseAccessStatus(
  host: unknown,
  hostId: unknown,
  credentialValid: boolean,
  targetHostIds: unknown,
): 200 | 401 | 403 {
  if (!isRecord(host) || host.host_id !== hostId || host.enabled !== true) return 403;
  if (credentialValid !== true) return 401;
  return isReleaseTarget(targetHostIds, hostId) ? 200 : 403;
}

/** Boolean compatibility wrapper for filtering and callers that need an allow/deny value. */
export function canHostAccessRelease(
  host: unknown,
  hostId: unknown,
  credentialValid: boolean,
  targetHostIds: unknown,
): boolean {
  return hostReleaseAccessStatus(host, hostId, credentialValid, targetHostIds) === 200;
}

export function selectTargetedReleases<T extends { payload?: unknown }>(
  releases: readonly T[],
  host: unknown,
  hostId: unknown,
  credentialValid: boolean,
): T[] {
  return releases.filter((release) => {
    const payload = isRecord(release.payload) ? release.payload : null;
    return payload !== null &&
      canHostAccessRelease(host, hostId, credentialValid, payload.target_host_ids);
  });
}
