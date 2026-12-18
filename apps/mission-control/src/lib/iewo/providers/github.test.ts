import test from "node:test";
import assert from "node:assert/strict";
import { GitHubProviderAdapter } from "./github";
import { makeIdempotencyKey, sha256, type OperationAuthority, type ProviderOperation } from "./core";

function makeOperation(content: string, expectedRevision: string | null = null): ProviderOperation {
  const fields = {
    provider: "github" as const,
    target: "acme/engineering:docs/notes.md",
    operation: "CREATE" as const,
    expectedRevision,
    contentDigest: sha256(content),
    actionId: "HSO-ACT-IEWO-TEST-001",
    scopeDigest: "scope-digest-test",
    approvalRef: "GOV-01-test-approval",
  };
  return { ...fields, idempotencyKey: makeIdempotencyKey(fields) };
}

test("GitHub adapter writes under an HSO lease and verifies exact provider read-back", async () => {
  const content = "# IEWO\n";
  let stored: { sha: string; content: string } | null = null;
  let writes = 0;
  let acquired = 0;
  let released = 0;
  const authority: OperationAuthority = {
    async acquire() {
      acquired += 1;
      return { leaseId: "lease-1", async release() { released += 1; } };
    },
  };
  const fetcher: typeof fetch = async (_input, init = {}) => {
    const method = init.method ?? "GET";
    if (method === "GET" && stored === null) return new Response("not found", { status: 404 });
    if (method === "GET" && stored) return Response.json(stored);
    if (method === "PUT") {
      writes += 1;
      const payload = JSON.parse(String(init.body)) as { content: string };
      stored = { sha: "blob-created-1", content: payload.content };
      return Response.json({ content: stored });
    }
    return new Response("unexpected", { status: 500 });
  };
  const adapter = new GitHubProviderAdapter("unit-test-token", authority, fetcher);
  const operation = makeOperation(content);

  const first = await adapter.writeFile({
    owner: "acme",
    repo: "engineering",
    path: "docs/notes.md",
    branch: "feature",
    content,
    message: "docs: test",
    operation,
  });
  assert.equal(first.status, "READ_BACK_VERIFIED");
  assert.equal(first.digest, sha256(content));
  assert.equal(writes, 1);
  assert.equal(acquired, 1);
  assert.equal(released, 1);

  const second = await adapter.writeFile({
    owner: "acme",
    repo: "engineering",
    path: "docs/notes.md",
    branch: "feature",
    content,
    message: "docs: retry",
    operation,
  });
  assert.equal(second.status, "ALREADY_APPLIED");
  assert.equal(writes, 1, "duplicate operation must not write again");
  assert.equal(acquired, 1, "already-applied state must not acquire a write lease");
});

test("GitHub adapter rejects stale blob SHA before acquiring a write lease", async () => {
  const content = "desired";
  let acquired = 0;
  const authority: OperationAuthority = {
    async acquire() {
      acquired += 1;
      return { leaseId: "lease-1", async release() {} };
    },
  };
  const fetcher: typeof fetch = async () => Response.json({
    sha: "provider-current",
    content: Buffer.from("different").toString("base64"),
  });
  const adapter = new GitHubProviderAdapter("unit-test-token", authority, fetcher);
  const operation = makeOperation(content, "approved-base");
  const result = await adapter.writeFile({
    owner: "acme",
    repo: "engineering",
    path: "docs/notes.md",
    branch: "feature",
    content,
    message: "docs: conflict",
    operation,
  });
  assert.equal(result.status, "CONFLICT");
  assert.equal(acquired, 0);
});
