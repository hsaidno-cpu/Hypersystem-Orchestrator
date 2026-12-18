import {
  acquireOperationLease,
  assertApprovedOperation,
  digestJson,
  paginateCursor,
  retryRead,
  type OperationAuthority,
  type ProviderOperation,
} from "./core";

const API = "https://api.notion.com/v1";
const NOTION_VERSION = "2026-03-11";
type NotionBlock = Record<string, unknown>;

function plainText(block: NotionBlock): string {
  const type = typeof block.type === "string" ? block.type : "";
  const data = block[type] as { rich_text?: Array<{ plain_text?: string; text?: { content?: string } }> } | undefined;
  return (data?.rich_text ?? []).map((item) => item.plain_text ?? item.text?.content ?? "").join("");
}

function blockFingerprint(block: NotionBlock) {
  const type = typeof block.type === "string" ? block.type : "";
  const data = block[type] as Record<string, unknown> | undefined;
  const richText = Array.isArray(data?.rich_text) ? data.rich_text as Array<Record<string, unknown>> : [];
  return {
    type,
    text: richText.map((item) => {
      const text = item.text as { content?: string } | undefined;
      return String(item.plain_text ?? text?.content ?? "");
    }),
    url: typeof data?.url === "string" ? data.url : null,
    checked: typeof data?.checked === "boolean" ? data.checked : null,
  };
}

function verifiesAppendedContent(readBack: NotionBlock[], marker: string, intended: NotionBlock[]): boolean {
  const index = readBack.findIndex((block) => plainText(block) === marker);
  if (index < 0) return false;
  const saved = readBack.slice(index + 1, index + 1 + intended.length);
  return saved.length === intended.length &&
    digestJson(saved.map(blockFingerprint)) === digestJson(intended.map(blockFingerprint));
}

export class NotionProviderAdapter {
  constructor(
    private readonly token: string,
    private readonly authority: OperationAuthority,
    private readonly fetcher: typeof fetch = fetch,
  ) {
    if (!token) throw new Error("NOTION_TOKEN is not configured.");
  }

  private request(path: string, init: RequestInit = {}) {
    return this.fetcher(API + path, {
      ...init,
      headers: {
        Authorization: "Bearer " + this.token,
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
        ...(init.headers ?? {}),
      },
    });
  }

  private read(path: string) {
    return retryRead(() => this.request(path));
  }

  async listAllBlockChildren(blockId: string): Promise<NotionBlock[]> {
    const result = await paginateCursor<NotionBlock>(async (cursor) => {
      const params = new URLSearchParams({ page_size: "100" });
      if (cursor) params.set("start_cursor", cursor);
      const response = await this.read(`/blocks/${encodeURIComponent(blockId)}/children?${params}`);
      if (!response.ok) throw new Error("NOTION_READ_FAILED: HTTP " + response.status);
      const data = await response.json() as { results: NotionBlock[]; has_more: boolean; next_cursor: string | null };
      return { results: data.results, has_more: data.has_more, next_cursor: data.next_cursor };
    });
    return result.items;
  }

  /**
   * Appends a deterministic operation marker and verifies marker + normalized content on read-back.
   * The injected HSO/HACP OperationAuthority acquires the canonical Action Ledger lease and
   * validates GOV-01 approval. Notion lacks atomic revision CAS; last_edited_time is only a
   * conflict detector, so the canonical lease serializes IEWO-authorized writes.
   */
  async appendOnce(input: {
    pageId: string;
    blocks: NotionBlock[];
    operation: ProviderOperation;
  }): Promise<{ status: string; revision?: string; digest: string; detail: string }> {
    assertApprovedOperation(input.operation);
    const desiredDigest = digestJson(input.blocks);
    if (desiredDigest !== input.operation.contentDigest) {
      throw new Error("CONTENT_DIGEST_MISMATCH: Notion block payload does not match the approved digest.");
    }
    if (input.operation.provider !== "notion" || input.operation.operation !== "APPEND" || input.operation.target !== input.pageId) {
      throw new Error("SCOPE_MISMATCH: provider operation does not match the target page and APPEND operation.");
    }
    const markerText = `IEWO-OPERATION-V1:${input.operation.idempotencyKey}:${desiredDigest}`;
    const pagePath = `/pages/${encodeURIComponent(input.pageId)}`;
    const pageResponse = await this.read(pagePath);
    if (!pageResponse.ok) return { status: "READ_FAILED", digest: desiredDigest, detail: "Page revision could not be read; no append attempted." };
    const page = await pageResponse.json() as { last_edited_time?: string };
    const originalRevision = page.last_edited_time ?? null;

    // Reconcile the stable operation marker before comparing the old base revision.
    // A successful first append changes last_edited_time; retry must still discover
    // the existing operation and return ALREADY_APPLIED instead of CONFLICT.
    const existing = await this.listAllBlockChildren(input.pageId);
    const existingMarker = existing.find((block) => plainText(block).startsWith("IEWO-OPERATION-V1:" + input.operation.idempotencyKey + ":"));
    if (existingMarker) {
      return verifiesAppendedContent(existing, markerText, input.blocks)
        ? { status: "ALREADY_APPLIED", digest: desiredDigest, detail: "Operation marker and appended content were found; duplicate append skipped." }
        : { status: "CONFLICT", digest: desiredDigest, detail: "Operation key exists, but its saved payload differs from the intended content." };
    }

    if (originalRevision !== input.operation.expectedRevision) {
      return { status: "CONFLICT", revision: originalRevision ?? undefined, digest: desiredDigest, detail: "Notion last_edited_time differs from the expected base revision." };
    }

    const lease = await acquireOperationLease(this.authority, input.operation);
    try {
      const beforeWrite = await this.read(pagePath);
      if (!beforeWrite.ok) return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Page could not be re-read before append." };
      const latest = await beforeWrite.json() as { last_edited_time?: string };
      if ((latest.last_edited_time ?? null) !== originalRevision) {
        return { status: "CONFLICT", revision: latest.last_edited_time, digest: desiredDigest, detail: "Notion page changed after the initial read; append rejected." };
      }

      const children = [
        { object: "block", type: "paragraph", paragraph: { rich_text: [{ type: "text", text: { content: markerText } }] } },
        ...input.blocks,
      ];
      try {
        const write = await this.request(`/blocks/${encodeURIComponent(input.pageId)}/children`, {
          method: "PATCH",
          body: JSON.stringify({ children }),
        });
        if (!write.ok) {
          const check = await this.listAllBlockChildren(input.pageId).catch(() => []);
          if (verifiesAppendedContent(check, markerText, input.blocks)) {
            return { status: "ALREADY_APPLIED", digest: desiredDigest, detail: "Write response was ambiguous; marker and payload confirmed by read-back." };
          }
          return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Append response was not definitive. Read back before any retry." };
        }
      } catch {
        const check = await this.listAllBlockChildren(input.pageId).catch(() => []);
        if (verifiesAppendedContent(check, markerText, input.blocks)) {
          return { status: "ALREADY_APPLIED", digest: desiredDigest, detail: "Network error occurred after commit; marker and payload confirmed by read-back." };
        }
        return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Transport failed; outcome could not be established." };
      }

      const readBack = await this.listAllBlockChildren(input.pageId);
      if (!verifiesAppendedContent(readBack, markerText, input.blocks)) {
        return { status: "READ_BACK_MISMATCH", digest: desiredDigest, detail: "Notion marker exists without an exact normalized content match." };
      }
      const afterPage = await this.read(pagePath);
      const after = afterPage.ok ? await afterPage.json() as { last_edited_time?: string } : {};
      return { status: "READ_BACK_VERIFIED", revision: after.last_edited_time, digest: desiredDigest, detail: "Operation marker and normalized blocks matched after complete Notion child pagination." };
    } finally {
      await lease.release().catch(() => undefined);
    }
  }
}
