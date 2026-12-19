import test from "node:test";
import assert from "node:assert/strict";
import {
  classifyCurrentState,
  digestJson,
  makeIdempotencyKey,
  paginateCursor,
  paginateLinkHeader,
  paginateRange,
  retryRead,
} from "./core";

test("link-header pagination follows next and stops at terminal page", async () => {
  const calls: string[] = [];
  const result = await paginateLinkHeader<number>(
    "https://provider.test/items?page=1",
    async (url) => {
      calls.push(url);
      if (url.endsWith("page=1")) {
        return new Response(JSON.stringify([1, 2]), {
          headers: { Link: '<https://provider.test/items?page=2>; rel="next"' },
        });
      }
      return new Response(JSON.stringify([3]));
    },
  );
  assert.deepEqual(result.items, [1, 2, 3]);
  assert.equal(result.pagesRead, 2);
  assert.equal(calls.length, 2);
});

test("cursor pagination requires a cursor when has_more is true", async () => {
  await assert.rejects(
    () => paginateCursor(async () => ({ results: [1], has_more: true, next_cursor: null })),
    /PAGINATION_CURSOR_MISSING/,
  );
});

test("cursor pagination rejects repeated cursors rather than looping", async () => {
  await assert.rejects(
    () => paginateCursor(async (cursor) => ({
      results: [cursor ?? "first"],
      has_more: true,
      next_cursor: cursor === null ? "cursor-a" : "cursor-a",
    })),
    /PAGINATION_LOOP/,
  );
});

test("range pagination follows the complete result range", async () => {
  const result = await paginateRange(async (from) => ({
    items: from === 0 ? [1, 2] : [3, 4],
    contentRange: from === 0 ? "0-1/4" : "2-3/4",
  }), 2);
  assert.deepEqual(result.items, [1, 2, 3, 4]);
  assert.equal(result.pagesRead, 2);
});

test("safe provider reads retry 429 then recover but keep a strict attempt bound", async () => {
  let attempts = 0;
  const response = await retryRead(async () => {
    attempts += 1;
    return attempts === 1
      ? new Response("rate limited", { status: 429, headers: { "retry-after": "0" } })
      : new Response("ok", { status: 200 });
  });
  assert.equal(response.status, 200);
  assert.equal(attempts, 2);
});

test("operation key is stable and changes with the approved base or scope", () => {
  const input = {
    provider: "github" as const,
    target: "org/repo:path",
    operation: "UPDATE" as const,
    expectedRevision: "base-sha",
    contentDigest: "a".repeat(64),
    actionId: "ACT-100",
    scopeDigest: "scope-v1",
  };
  assert.equal(makeIdempotencyKey(input), makeIdempotencyKey(input));
  assert.notEqual(makeIdempotencyKey(input), makeIdempotencyKey({ ...input, expectedRevision: "new-base" }));
  assert.notEqual(makeIdempotencyKey(input), makeIdempotencyKey({ ...input, scopeDigest: "scope-v2" }));
});

test("canonical JSON digest does not depend on object insertion order", () => {
  assert.equal(digestJson({ b: 1, a: 2 }), digestJson({ a: 2, b: 1 }));
});

test("classifies identical content as already applied and stale base as conflict", () => {
  assert.equal(classifyCurrentState({
    currentRevision: "new",
    expectedRevision: "old",
    currentDigest: "expected",
    desiredDigest: "expected",
  }), "ALREADY_APPLIED");
  assert.equal(classifyCurrentState({
    currentRevision: "new",
    expectedRevision: "old",
    currentDigest: "different",
    desiredDigest: "expected",
  }), "CONFLICT");
  assert.equal(classifyCurrentState({
    currentRevision: "old",
    expectedRevision: "old",
    currentDigest: null,
    desiredDigest: "expected",
  }), "READY_TO_APPLY");
});
