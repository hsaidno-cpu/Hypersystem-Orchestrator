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

export function hasLiveRuntimeEvidence(value: unknown): boolean {
  if (!isRecord(value)) return false;
  if (!isHttpsEvidenceRef(value.deployment_ref) || !isHttpsEvidenceRef(value.runtime_invocation_ref)) return false;
  if (!Array.isArray(value.test_results) || value.test_results.length === 0) return false;
  if (value.test_results.some((test) => !isRecord(test) || test.status !== "PASS")) return false;
  return value.test_results.some((test) =>
    isRecord(test) &&
    test.scope === "LIVE_HOST_RUNTIME" &&
    test.status === "PASS" &&
    isHttpsEvidenceRef(test.evidence_ref)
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
