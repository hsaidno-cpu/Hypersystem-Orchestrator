import test from "node:test";
import assert from "node:assert/strict";
import { SupabaseProviderAdapter } from "./supabase";
import { digestJson, makeIdempotencyKey, type OperationAuthority, type ProviderOperation } from "./core";

function makeOperation(row: Record<string, unknown>, baseRevision: string): ProviderOperation {
  const fields = {
    provider: "supabase" as const,
    target: "iewo_test_records/record-1",
    operation: "UPDATE" as const,
    expectedRevision: baseRevision,
    contentDigest: digestJson(row),
    actionId: "HSO-ACT-IEWO-SUPABASE-TEST-001",
    scopeDigest: "supabase-scope-test",
    approvalRef: "GOV-01-supabase-test",
  };
  return { ...fields, idempotencyKey: makeIdempotencyKey(fields) };
}

test("Supabase adapter applies revision-conditional update and verifies stable-row read-back", async () => {
  let stored: Record<string, unknown> = {
    id: "record-1",
    revision: "r1",
    content_digest: null,
    value: "before",
  };
  let patchCount = 0;
  let acquired = 0;
  let released = 0;
  const authority: OperationAuthority = {
    async acquire() {
      acquired += 1;
      return { leaseId: "supabase-lease", async release() { released += 1; } };
    },
  };
  const fetcher: typeof fetch = async (input, init = {}) => {
    const url = new URL(String(input));
    const method = init.method ?? "GET";
    if (url.pathname.endsWith("/rest/v1/iewo_test_records") && method === "GET") {
      return Response.json([stored]);
    }
    if (url.pathname.endsWith("/rest/v1/iewo_test_records") && method === "PATCH") {
      patchCount += 1;
      stored = { ...stored, ...(JSON.parse(String(init.body)) as Record<string, unknown>) };
      return Response.json([stored]);
    }
    return new Response("unexpected", { status: 500 });
  };
  const adapter = new SupabaseProviderAdapter(
    "https://project.supabase.co",
    "publishable-test-key",
    "user-scoped-test-token",
    authority,
    fetcher,
  );
  const row = { id: "record-1", revision: "r2", value: "after" };
  const result = await adapter.updateVersionedRow({
    table: "iewo_test_records",
    idColumn: "id",
    idValue: "record-1",
    revisionColumn: "revision",
    expectedRevision: "r1",
    digestColumn: "content_digest",
    row,
    operation: makeOperation(row, "r1"),
  });
  assert.equal(result.status, "READ_BACK_VERIFIED");
  assert.equal(result.revision, "r2");
  assert.equal(patchCount, 1);
  assert.equal(acquired, 1);
  assert.equal(released, 1);
});

test("Supabase adapter refuses stale revision without PATCH", async () => {
  let patchCount = 0;
  const authority: OperationAuthority = {
    async acquire() {
      return { leaseId: "never-used", async release() {} };
    },
  };
  const fetcher: typeof fetch = async (_input, init = {}) => {
    if ((init.method ?? "GET") === "PATCH") patchCount += 1;
    return Response.json([{ id: "record-1", revision: "r3", content_digest: null }]);
  };
  const adapter = new SupabaseProviderAdapter(
    "https://project.supabase.co",
    "publishable-test-key",
    "user-scoped-test-token",
    authority,
    fetcher,
  );
  const row = { id: "record-1", revision: "r4", value: "desired" };
  const result = await adapter.updateVersionedRow({
    table: "iewo_test_records",
    idColumn: "id",
    idValue: "record-1",
    revisionColumn: "revision",
    expectedRevision: "r2",
    digestColumn: "content_digest",
    row,
    operation: makeOperation(row, "r2"),
  });
  assert.equal(result.status, "CONFLICT");
  assert.equal(patchCount, 0);
});
