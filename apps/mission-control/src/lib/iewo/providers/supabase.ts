import {
  acquireOperationLease,
  assertApprovedOperation,
  classifyCurrentState,
  digestJson,
  paginateRange,
  retryRead,
  type OperationAuthority,
  type ProviderOperation,
} from "./core";

export class SupabaseProviderAdapter {
  constructor(
    private readonly projectUrl: string,
    private readonly apiKey: string,
    private readonly userAccessToken: string,
    private readonly authority: OperationAuthority,
    private readonly fetcher: typeof fetch = fetch,
  ) {
    if (!projectUrl || !apiKey || !userAccessToken) {
      throw new Error("Supabase URL, publishable key and user-scoped access token are required.");
    }
  }

  private request(path: string, init: RequestInit = {}) {
    return this.fetcher(this.projectUrl.replace(/\/$/, "") + "/rest/v1/" + path, {
      ...init,
      headers: {
        apikey: this.apiKey,
        Authorization: "Bearer " + this.userAccessToken,
        ...(init.headers ?? {}),
      },
    });
  }

  private read(path: string, init: RequestInit = {}) {
    return retryRead(() => this.request(path, init));
  }

  async listRows<T>(table: string, pageSize = 100, orderColumn = "id"): Promise<T[]> {
    if (![table, orderColumn].every((value) => /^[a-z][a-z0-9_]*$/i.test(value))) {
      throw new Error("Invalid table or ordering column identifier.");
    }
    const result = await paginateRange<T>(async (from, to) => {
      const response = await this.read(`${table}?select=*&order=${encodeURIComponent(orderColumn)}.asc`, {
        headers: { Range: `${from}-${to}`, Prefer: "count=exact" },
      });
      if (!response.ok) throw new Error("SUPABASE_READ_FAILED: HTTP " + response.status);
      return { items: await response.json() as T[], contentRange: response.headers.get("content-range") };
    }, pageSize);
    return result.items;
  }

  async updateVersionedRow(input: {
    table: string;
    idColumn: string;
    idValue: string;
    revisionColumn: string;
    expectedRevision: string | null;
    digestColumn: string;
    row: Record<string, unknown>;
    operation: ProviderOperation;
  }): Promise<{ status: string; digest: string; revision?: string; detail: string }> {
    assertApprovedOperation(input.operation);
    if (![input.table, input.idColumn, input.revisionColumn, input.digestColumn].every((v) => /^[a-z][a-z0-9_]*$/i.test(v))) {
      throw new Error("Invalid table/column identifier.");
    }
    if (input.operation.provider !== "supabase" || input.operation.target !== input.table + "/" + input.idValue) {
      throw new Error("SCOPE_MISMATCH: provider operation does not match the requested table and row.");
    }
    const desiredDigest = digestJson(input.row);
    if (desiredDigest !== input.operation.contentDigest) {
      throw new Error("CONTENT_DIGEST_MISMATCH: row payload does not match the approved digest.");
    }
    const query = new URLSearchParams({ select: "*", [input.idColumn]: "eq." + input.idValue, limit: "2" });
    const read = await this.read(`${input.table}?${query}`);
    if (!read.ok) return { status: "READ_FAILED", digest: desiredDigest, detail: "Row revision could not be read; no update attempted." };
    const rows = await read.json() as Array<Record<string, unknown>>;
    if (rows.length > 1) return { status: "CONFLICT", digest: desiredDigest, detail: "Stable key matched multiple rows." };
    const current = rows[0] ?? null;
    const currentDigest = current && typeof current[input.digestColumn] === "string" ? String(current[input.digestColumn]) : null;
    const currentRevision = current ? String(current[input.revisionColumn] ?? "") || null : null;
    const state = classifyCurrentState({
      currentRevision,
      expectedRevision: input.expectedRevision,
      currentDigest,
      desiredDigest,
    });
    if (state === "ALREADY_APPLIED") {
      return { status: state, digest: desiredDigest, revision: currentRevision ?? undefined, detail: "Exact row digest already exists; duplicate write skipped." };
    }
    if (state === "CONFLICT") {
      return { status: state, digest: desiredDigest, revision: currentRevision ?? undefined, detail: "Row revision differs from the expected base; write rejected." };
    }
    if ((!current && input.operation.operation !== "CREATE") || (current && input.operation.operation !== "UPDATE")) {
      return { status: "CONFLICT", digest: desiredDigest, revision: currentRevision ?? undefined, detail: "Operation kind does not match whether the stable row exists; CREATE and UPDATE cannot be interchanged." };
    }

    const lease = await acquireOperationLease(this.authority, input.operation);
    try {
      const body = { ...input.row, [input.digestColumn]: desiredDigest };
      let write: Response;
      if (!current) {
        write = await this.request(`${input.table}?on_conflict=${encodeURIComponent(input.idColumn)}`, {
          method: "POST",
          headers: { "Content-Type": "application/json", Prefer: "resolution=ignore-duplicates,return=representation" },
          body: JSON.stringify(body),
        });
      } else {
        const updateQuery = new URLSearchParams({
          [input.idColumn]: "eq." + input.idValue,
          [input.revisionColumn]: "eq." + String(input.expectedRevision),
        });
        write = await this.request(`${input.table}?${updateQuery}`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json", Prefer: "return=representation" },
          body: JSON.stringify(body),
        });
      }
      if (!write.ok && write.status !== 409 && write.status !== 412) {
        return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Write response was not definitive; read back before any retry." };
      }

      const verifyQuery = new URLSearchParams({ select: "*", [input.idColumn]: "eq." + input.idValue, limit: "2" });
      const verify = await this.read(`${input.table}?${verifyQuery}`);
      if (!verify.ok) return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Write response was ambiguous and row read-back failed." };
      const savedRows = await verify.json() as Array<Record<string, unknown>>;
      if (savedRows.length === 1 && savedRows[0][input.digestColumn] === desiredDigest) {
        return {
          status: write.ok ? "READ_BACK_VERIFIED" : "ALREADY_APPLIED",
          digest: desiredDigest,
          revision: String(savedRows[0][input.revisionColumn] ?? ""),
          detail: "Row was read back by stable ID and matched the requested content digest.",
        };
      }
      if (savedRows.length === 1) {
        return { status: "CONFLICT", digest: desiredDigest, revision: String(savedRows[0][input.revisionColumn] ?? ""), detail: "Concurrent row revision won the conditional write; no overwrite attempted." };
      }
      return { status: "READ_BACK_MISMATCH", digest: desiredDigest, detail: "Read-back did not find exactly one stable row with the expected digest." };
    } finally {
      await lease.release().catch(() => undefined);
    }
  }
}
