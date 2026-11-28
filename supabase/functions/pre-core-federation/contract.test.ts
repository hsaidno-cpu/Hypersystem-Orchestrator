import { hasLiveRuntimeEvidence, hasPackageAcceptanceEvidence, isReleaseTarget, parseTargetHostIds, selectReleaseTargetHosts } from "./contract.ts";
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
  const packageReceipt = {
    deployment_ref: null,
    runtime_invocation_ref: null,
    test_results: [{ scope: "PACKAGE_CI", status: "PASS", evidence_ref: "https://ci.example.com/run/1" }],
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
    test_results: [{ scope: "LIVE_HOST_RUNTIME", status: "PASS", evidence_ref: "https://logs.example.com/tests/runtime-123" }],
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
