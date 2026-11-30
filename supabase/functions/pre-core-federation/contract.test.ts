import { canHostAccessRelease, hasLiveRuntimeEvidence, hasPackageAcceptanceEvidence, hostReleaseAccessStatus, isReleaseTarget, parseTargetHostIds, selectReleaseTargetHosts, selectTargetedReleases, validateGitHubActionsProvenance } from "./contract.ts";
Deno.test("target host list must be non-empty, string-only and unique", () => {
  if (parseTargetHostIds(["asfree-rpeds", "pre-standalone"])?.length !== 2) throw new Error("valid target host list rejected");
  for (const invalid of [null, [], [" "], ["hso", 4], ["hso", "hso"]]) {
    if (parseTargetHostIds(invalid) !== null) throw new Error("invalid target host list accepted");
  }
});
Deno.test("a targeted host is selected and a non-target host is excluded", () => {
  const hosts = [
    { host_id: "asfree-rpeds", host_name: "A.S.F.R.E.E / RPEDS" },
    { host_id: "hsar", host_name: "HSAR" },
  ];
  const selected = selectReleaseTargetHosts(hosts, ["asfree-rpeds"]);
  if (selected.length !== 1 || selected[0].host_id !== "asfree-rpeds") {
    throw new Error("targeted host was not selected exclusively");
  }
  if (!isReleaseTarget(["asfree-rpeds"], "asfree-rpeds")) {
    throw new Error("explicit release target was rejected");
  }
  if (isReleaseTarget(["asfree-rpeds"], "hsar")) {
    throw new Error("non-target host was authorized");
  }
  if (selectReleaseTargetHosts(hosts, null).length !== 0) {
    throw new Error("invalid target list did not fail closed");
  }
});

Deno.test("package acceptance is distinct from live runtime verification", () => {
  const packageRunUrl = "https://github.com/hsaidno-cpu/A.S.F.R.E.E/actions/runs/46037511347";
  const packageReceipt = {
    deployment_ref: null,
    runtime_invocation_ref: null,
    acceptance_evidence: {
      repository_full_name: "hsaidno-cpu/A.S.F.R.E.E",
      workflow_path: ".github/workflows/pre-rpeds-host-adopt.yml",
      run_id: 46037511347,
      run_url: packageRunUrl,
      head_sha: "e71d367a0ba837ae5eeaed0323d58ca70c4bcdb0",
      run_status: "completed",
      conclusion: "success",
    },
    test_results: [{ scope: "PACKAGE_CI", status: "PASS", evidence_ref: packageRunUrl }],
  };
  if (!hasPackageAcceptanceEvidence(packageReceipt)) {
    throw new Error("package CI evidence was rejected");
  }
  if (hasLiveRuntimeEvidence(packageReceipt)) {
    throw new Error("package CI evidence was incorrectly treated as runtime verification");
  }
});

Deno.test("live runtime verification requires deployment and invocation evidence", () => {
  const envelope = {
    deployment_ref: "https://deploy.example.com/releases/abc",
    runtime_invocation_ref: "https://logs.example.com/invocations/123",
    acceptance_evidence: { runtime_attestation_verified: true, runtime_attestation_id: "runtime-proof-12345678", runtime_attestation_payload_sha256: "a".repeat(64) },
    test_results: [{ scope: "LIVE_HOST_RUNTIME", status: "PASS", evidence_ref: "https://logs.example.com/invocations/123" }],
  };
  if (!hasLiveRuntimeEvidence(envelope)) throw new Error("complete runtime evidence rejected");
});
Deno.test("CI-only evidence cannot produce runtime VERIFIED", () => {
  const ciOnly = {
    deployment_ref: "https://deploy.example.com/releases/abc",
    runtime_invocation_ref: "https://logs.example.com/invocations/123",
    test_results: [{ scope: "CI", status: "PASS", evidence_ref: "https://ci.example.com/run/1" }],
  };
  if (hasLiveRuntimeEvidence(ciOnly)) throw new Error("CI-only evidence accepted");
});
Deno.test("missing deployment reference cannot produce runtime VERIFIED", () => {
  const invalid = {
    deployment_ref: null,
    runtime_invocation_ref: "https://logs.example.com/invocations/123",
    test_results: [{ scope: "LIVE_HOST_RUNTIME", status: "PASS", evidence_ref: "https://logs.example.com/tests/runtime-123" }],
  };
  if (hasLiveRuntimeEvidence(invalid)) throw new Error("missing deployment reference accepted");
});


Deno.test("negative acceptance: valid host outside target receives HTTP 403", () => {
  const status = hostReleaseAccessStatus({ host_id: "hsar", enabled: true }, "hsar", true, ["asfree-rpeds"]);
  if (status !== 403) throw new Error(`non-target host expected 403, got ${status}`);
  if (canHostAccessRelease({ host_id: "hsar", enabled: true }, "hsar", true, ["asfree-rpeds"])) {
    throw new Error("valid non-target host was authorized");
  }
});

Deno.test("negative acceptance: targeted but disabled host receives HTTP 403", () => {
  const status = hostReleaseAccessStatus({ host_id: "hsar", enabled: false }, "hsar", true, ["hsar"]);
  if (status !== 403) throw new Error(`disabled target host expected 403, got ${status}`);
});

Deno.test("negative acceptance: channel subscription does not override target set (HTTP 403)", () => {
  const subscribed = { host_id: "hsar", enabled: true, subscribed_channel: "stable" };
  const status = hostReleaseAccessStatus(subscribed, "hsar", true, ["asfree-rpeds"]);
  if (status !== 403) throw new Error(`channel subscription bypass expected 403, got ${status}`);
});

Deno.test("negative acceptance: valid credentials with invalid target IDs receive HTTP 403", () => {
  const host = { host_id: "hsar", enabled: true };
  for (const targets of [null, [], ["other-host"], ["hsar", "hsar"]]) {
    const status = hostReleaseAccessStatus(host, "hsar", true, targets);
    if (status !== 403) throw new Error(`invalid targets expected 403, got ${status}`);
  }
});

Deno.test("negative acceptance: historical release not targeted to host receives HTTP 403 and is not exposed", () => {
  const host = { host_id: "hsar", enabled: true };
  const releases = [
    { event_id: "old-release", payload: { target_host_ids: ["asfree-rpeds"] } },
    { event_id: "new-release", payload: { target_host_ids: ["pre-standalone"] } },
  ];
  if (hostReleaseAccessStatus(host, "hsar", true, releases[0].payload.target_host_ids) !== 403) {
    throw new Error("historical non-target release did not fail with 403");
  }
  if (selectTargetedReleases(releases, host, "hsar", true).length !== 0) {
    throw new Error("historical non-target release was exposed");
  }
});

Deno.test("positive acceptance: enabled authenticated target host receives HTTP 200", () => {
  const status = hostReleaseAccessStatus({ host_id: "hsar", enabled: true }, "hsar", true, ["hsar"]);
  if (status !== 200 || !canHostAccessRelease({ host_id: "hsar", enabled: true }, "hsar", true, ["hsar"])) {
    throw new Error("enabled target host did not pass HTTP status oracle");
  }
});

Deno.test("package acceptance requires structured GitHub run provenance", () => {
  const runUrl = "https://github.com/hsaidno-cpu/A.S.F.R.E.E/actions/runs/46037511347";
  const valid = {
    deployment_ref: null,
    runtime_invocation_ref: null,
    acceptance_evidence: {
      repository_full_name: "hsaidno-cpu/A.S.F.R.E.E",
      workflow_path: ".github/workflows/pre-rpeds-host-adopt.yml",
      run_id: 46037511347,
      run_url: runUrl,
      head_sha: "e71d367a0ba837ae5eeaed0323d58ca70c4bcdb0",
      run_status: "completed",
      conclusion: "success",
    },
    test_results: [{ scope: "PACKAGE_CI", status: "PASS", evidence_ref: runUrl }],
  };
  if (!hasPackageAcceptanceEvidence(valid)) throw new Error("structured package evidence rejected");
  const badOrigin = { ...valid, acceptance_evidence: { ...valid.acceptance_evidence, run_url: "https://ci.example.com/run/1" } };
  if (hasPackageAcceptanceEvidence(badOrigin)) throw new Error("non-GitHub run origin accepted");
  const badScope = { ...valid, test_results: [{ scope: "LIVE_HOST_RUNTIME", status: "PASS", evidence_ref: runUrl }] };
  if (hasPackageAcceptanceEvidence(badScope)) throw new Error("runtime scope accepted as package CI");
});


Deno.test("runtime evidence without server-verified attestation is rejected", () => {
  const forged = {deployment_ref:"https://deploy.example/deploy/1",runtime_invocation_ref:"https://runtime.example/invoke/1",
    test_results:[{scope:"LIVE_HOST_RUNTIME",status:"PASS",evidence_ref:"https://runtime.example/invoke/1"}]};
  if(hasLiveRuntimeEvidence(forged)) throw new Error("unsigned runtime evidence accepted");
});

Deno.test("GitHub provenance binds repository, workflow, branch, event, SHA and required jobs", () => {
  const url="https://github.com/hsaidno-cpu/A.S.F.R.E.E/actions/runs/46037511347";
  const evidence={repository_full_name:"hsaidno-cpu/A.S.F.R.E.E",workflow_path:".github/workflows/pre-rpeds-host-adopt.yml",
    run_id:46037511347,run_url:url,head_sha:"e71d367a0ba837ae5eeaed0323d58ca70c4bcdb0"};
  const policy={enabled:true,repository_id:1464069866,repository_full_name:"hsaidno-cpu/A.S.F.R.E.E",
    workflow_path:evidence.workflow_path,branch:"main",allowed_events:["workflow_dispatch"],required_job_names:["accept-release"]};
  const run={id:46037511347,html_url:url,path:evidence.workflow_path,head_sha:evidence.head_sha,head_branch:"main",
    event:"workflow_dispatch",status:"completed",conclusion:"success",
    repository:{id:1464069866,full_name:"hsaidno-cpu/A.S.F.R.E.E"},
    head_repository:{id:1464069866,full_name:"hsaidno-cpu/A.S.F.R.E.E"}};
  const jobs=[{id:140636559766,name:"accept-release",status:"completed",conclusion:"success"}];
  const pkgTests=[{scope:"PACKAGE_CI",status:"PASS",evidence_ref:url}];
  if(!validateGitHubActionsProvenance(evidence,policy,run,jobs,pkgTests)) throw new Error("valid provenance rejected");
  for(const bad of [{...run,head_branch:"feature/x"},{...run,event:"pull_request"},
    {...run,head_repository:{id:55,full_name:"fork/repo"}},{...run,head_sha:"b".repeat(40)}]){
    if(validateGitHubActionsProvenance(evidence,policy,bad,jobs,pkgTests)) throw new Error("mismatched run accepted");
  }
  if(validateGitHubActionsProvenance(evidence,policy,run,[],pkgTests)) throw new Error("missing required job accepted");
});
