import { createHash } from "node:crypto";

export type ProviderId = "github" | "notion" | "supabase";
export type WriteDisposition = "READY_TO_APPLY" | "ALREADY_APPLIED" | "CONFLICT" | "OUTCOME_UNKNOWN" | "READ_BACK_VERIFIED";

export interface ProviderOperation {
  provider: ProviderId;
  target: string;
  operation: "CREATE" | "UPDATE" | "APPEND";
  expectedRevision: string | null;
  contentDigest: string;
  idempotencyKey: string;
  actionId: string;
  scopeDigest: string;
  approvalRef?: string;
}

export interface OperationLease {
  leaseId: string;
  release(): Promise<void>;
}

export interface OperationAuthority {
  /** Validate canonical HSO Action, exact target/scope and GOV-01 approval where required. */
  acquire(operation: ProviderOperation): Promise<OperationLease>;
}

export interface PageResult<T> {
  items: T[];
  pagesRead: number;
}

export function sha256(value: string | Uint8Array): string {
  return createHash("sha256").update(value).digest("hex");
}

export function stableJson(value: unknown): string {
  if (value === undefined) return "null";
  if (value === null || typeof value !== "object") return JSON.stringify(value) ?? "null";
  if (Array.isArray(value)) return "[" + value.map(stableJson).join(",") + "]";
  const record = value as Record<string, unknown>;
  return "{" + Object.keys(record).sort().map((key) => JSON.stringify(key) + ":" + stableJson(record[key])).join(",") + "}";
}

export function digestJson(value: unknown): string {
  return sha256(stableJson(value));
}

export function makeIdempotencyKey(input: Omit<ProviderOperation, "idempotencyKey">): string {
  return sha256([
    input.provider,
    input.target,
    input.operation,
    input.expectedRevision ?? "NO_BASE",
    input.contentDigest,
    input.actionId,
    input.scopeDigest,
  ].join("\n"));
}

/** Structural validation only. Signature, issuer and Action Ledger state are delegated to OperationAuthority. */
export function assertApprovedOperation(operation: ProviderOperation): void {
  if (!operation.actionId.trim() || !operation.scopeDigest.trim() || !operation.approvalRef?.trim()) {
    throw new Error("GOVERNANCE_REQUIRED: bind this operation to an HSO Action ID, scope digest and GOV-01 approval reference.");
  }
  if (!/^[a-f0-9]{64}$/i.test(operation.contentDigest) || !/^[a-f0-9]{64}$/i.test(operation.idempotencyKey)) {
    throw new Error("OPERATION_IDENTITY_INVALID: SHA-256 content digest and deterministic idempotency key are required.");
  }
  const { idempotencyKey, ...fields } = operation;
  if (makeIdempotencyKey(fields) !== idempotencyKey) {
    throw new Error("IDEMPOTENCY_KEY_MISMATCH: operation key does not bind the exact target, base revision, digest and scope.");
  }
}

export async function acquireOperationLease(
  authority: OperationAuthority,
  operation: ProviderOperation,
): Promise<OperationLease> {
  const lease = await authority.acquire(operation);
  if (!lease?.leaseId?.trim() || typeof lease.release !== "function") {
    throw new Error("HSO_AUTHORITY_UNAVAILABLE: canonical HSO/HACP did not provide a scoped operation lease.");
  }
  return lease;
}

/** Bounded retries are restricted to reads. Non-idempotent writes are never blindly retried. */
export async function retryRead(
  request: () => Promise<Response>,
  attempts = 3,
  baseDelayMs = 150,
): Promise<Response> {
  for (let attempt = 0; attempt < attempts; attempt += 1) {
    const response = await request();
    const retryable = response.status === 429 || response.status >= 500;
    if (!retryable || attempt === attempts - 1) return response;
    const retryAfter = response.headers.get("retry-after");
    const retrySeconds = retryAfter && /^\d+(\.\d+)?$/.test(retryAfter) ? Number(retryAfter) * 1000 : null;
    const delay = Math.min(retrySeconds ?? baseDelayMs * (2 ** attempt), 1500);
    await new Promise((resolve) => setTimeout(resolve, delay));
  }
  throw new Error("READ_RETRY_EXHAUSTED");
}

export function classifyCurrentState(input: {
  currentRevision: string | null;
  expectedRevision: string | null;
  currentDigest: string | null;
  desiredDigest: string;
}): WriteDisposition {
  if (input.currentDigest && input.currentDigest === input.desiredDigest) return "ALREADY_APPLIED";
  if (input.currentRevision !== input.expectedRevision) return "CONFLICT";
  return "READY_TO_APPLY";
}

function parseNextLink(header: string | null): string | null {
  if (!header) return null;
  for (const part of header.split(",")) {
    const match = part.match(/<([^>]+)>\s*;\s*rel="?([^";]+)"?/i);
    if (match?.[2] === "next") return match[1];
  }
  return null;
}

export async function paginateLinkHeader<T>(
  initialUrl: string,
  request: (url: string) => Promise<Response>,
  maxPages = 100,
): Promise<PageResult<T>> {
  const items: T[] = [];
  const seen = new Set<string>();
  let next: string | null = initialUrl;
  let pagesRead = 0;
  while (next) {
    if (pagesRead >= maxPages) throw new Error("PAGINATION_LIMIT: provider exceeded the page bound.");
    if (seen.has(next)) throw new Error("PAGINATION_LOOP: provider returned a repeated next link.");
    seen.add(next);
    const response = await request(next);
    if (!response.ok) throw new Error("PROVIDER_READ_FAILED: HTTP " + response.status);
    const body = await response.json() as T[] | { items?: T[] };
    const pageItems = Array.isArray(body) ? body : body.items ?? [];
    items.push(...pageItems);
    pagesRead += 1;
    next = parseNextLink(response.headers.get("link"));
  }
  return { items, pagesRead };
}

export async function paginateCursor<T>(
  requestPage: (cursor: string | null) => Promise<{ results: T[]; has_more: boolean; next_cursor: string | null }>,
  maxPages = 100,
): Promise<PageResult<T>> {
  const items: T[] = [];
  const seen = new Set<string>();
  let cursor: string | null = null;
  let pagesRead = 0;
  while (true) {
    if (pagesRead >= maxPages) throw new Error("PAGINATION_LIMIT: provider exceeded the page bound.");
    if (cursor && seen.has(cursor)) throw new Error("PAGINATION_LOOP: provider returned a repeated cursor.");
    if (cursor) seen.add(cursor);
    const page = await requestPage(cursor);
    items.push(...page.results);
    pagesRead += 1;
    if (!page.has_more) return { items, pagesRead };
    if (!page.next_cursor) throw new Error("PAGINATION_CURSOR_MISSING: has_more is true without next_cursor.");
    cursor = page.next_cursor;
  }
}

export async function paginateRange<T>(
  requestPage: (from: number, to: number) => Promise<{ items: T[]; contentRange: string | null }>,
  pageSize = 100,
  maxPages = 100,
): Promise<PageResult<T>> {
  if (!Number.isInteger(pageSize) || pageSize < 1) throw new Error("pageSize must be a positive integer.");
  const items: T[] = [];
  for (let page = 0; page < maxPages; page += 1) {
    const from = page * pageSize;
    const to = from + pageSize - 1;
    const result = await requestPage(from, to);
    items.push(...result.items);
    const pagesRead = page + 1;
    const total = result.contentRange?.split("/")[1];
    if (result.items.length < pageSize || (total && total !== "*" && Number(total) <= to + 1)) {
      return { items, pagesRead };
    }
  }
  throw new Error("PAGINATION_LIMIT: provider exceeded the page bound.");
}
