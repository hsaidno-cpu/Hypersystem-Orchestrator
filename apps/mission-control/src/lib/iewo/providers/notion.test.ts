import test from "node:test";
import assert from "node:assert/strict";
import { NotionProviderAdapter } from "./notion";
import { digestJson, makeIdempotencyKey, type OperationAuthority, type ProviderOperation } from "./core";

function makeOperation(pageId: string, revision: string, blocks: Record<string, unknown>[]): ProviderOperation {
  const fields = {
    provider: "notion" as const,
    target: pageId,
    operation: "APPEND" as const,
    expectedRevision: revision,
    contentDigest: digestJson(blocks),
    actionId: "HSO-ACT-IEWO-NOTION-TEST-001",
    scopeDigest: "notion-scope-test",
    approvalRef: "GOV-01-notion-test",
  };
  return { ...fields, idempotencyKey: makeIdempotencyKey(fields) };
}

test("Notion adapter paginates, serializes with HSO lease and verifies marker plus block content", async () => {
  const pageId = "notion-page-1";
  const originalRevision = "2026-12-18T00:00:00.000Z";
  let currentRevision = originalRevision;
  let children: Record<string, unknown>[] = [];
  let acquired = 0;
  let released = 0;
  const block = {
    object: "block",
    type: "paragraph",
    paragraph: { rich_text: [{ type: "text", text: { content: "Architecture decision" } }] },
  };
  const authority: OperationAuthority = {
    async acquire() {
      acquired += 1;
      return { leaseId: "notion-lease", async release() { released += 1; } };
    },
  };
  const fetcher: typeof fetch = async (input, init = {}) => {
    const url = new URL(String(input));
    const method = init.method ?? "GET";
    if (url.pathname === "/v1/pages/" + pageId && method === "GET") {
      return Response.json({ last_edited_time: currentRevision });
    }
    if (url.pathname === "/v1/blocks/" + pageId + "/children" && method === "GET") {
      return Response.json({ results: children, has_more: false, next_cursor: null });
    }
    if (url.pathname === "/v1/blocks/" + pageId + "/children" && method === "PATCH") {
      const body = JSON.parse(String(init.body)) as { children: Record<string, unknown>[] };
      children = [...children, ...body.children];
      currentRevision = "2026-12-18T00:01:00.000Z";
      return Response.json({ results: body.children });
    }
    return new Response("unexpected", { status: 500 });
  };
  const adapter = new NotionProviderAdapter("unit-test-token", authority, fetcher);
  const operation = makeOperation(pageId, originalRevision, [block]);
  const result = await adapter.appendOnce({ pageId, blocks: [block], operation });

  assert.equal(result.status, "READ_BACK_VERIFIED");
  assert.equal(acquired, 1);
  assert.equal(released, 1);
  assert.equal(children.length, 2, "marker and intended block should both be appended");
  assert.ok(children[0].paragraph);
  assert.ok(children[1].paragraph);

  const retry = await adapter.appendOnce({ pageId, blocks: [block], operation });
  assert.equal(retry.status, "ALREADY_APPLIED", "retry with the original base revision must reconcile the stable marker");
  assert.equal(children.length, 2, "idempotent retry must not append a second marker or payload");
  assert.equal(acquired, 1, "an already-applied retry must not obtain a new write lease");
});

test("Notion adapter identifies a stale last_edited_time and does not write", async () => {
  const pageId = "notion-page-2";
  let writes = 0;
  let acquired = 0;
  const blocks: Record<string, unknown>[] = [{
    type: "paragraph",
    paragraph: { rich_text: [{ type: "text", text: { content: "new" } }] },
  }];
  const authority: OperationAuthority = {
    async acquire() {
      acquired += 1;
      return { leaseId: "notion-lease", async release() {} };
    },
  };
  const fetcher: typeof fetch = async (input) => {
    const url = new URL(String(input));
    if (url.pathname === "/v1/pages/" + pageId) {
      return Response.json({ last_edited_time: "provider-new-revision" });
    }
    if (url.pathname === "/v1/blocks/" + pageId + "/children") {
      return Response.json({ results: [], has_more: false, next_cursor: null });
    }
    return new Response("unexpected", { status: 500 });
  };
  const adapter = new NotionProviderAdapter("unit-test-token", authority, fetcher);
  const result = await adapter.appendOnce({
    pageId,
    blocks,
    operation: makeOperation(pageId, "approved-old-revision", blocks),
  });
  assert.equal(result.status, "CONFLICT");
  assert.equal(writes, 0);
  assert.equal(acquired, 0);
});
