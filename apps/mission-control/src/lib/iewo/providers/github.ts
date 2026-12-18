import {
  acquireOperationLease,
  assertApprovedOperation,
  classifyCurrentState,
  paginateLinkHeader,
  retryRead,
  sha256,
  type OperationAuthority,
  type ProviderOperation,
} from "./core";

const API = "https://api.github.com";

export class GitHubProviderAdapter {
  constructor(
    private readonly token: string,
    private readonly authority: OperationAuthority,
    private readonly fetcher: typeof fetch = fetch,
  ) {
    if (!token) throw new Error("GITHUB_TOKEN is not configured.");
  }

  private request(url: string, init: RequestInit = {}): Promise<Response> {
    return this.fetcher(url, {
      ...init,
      headers: {
        Accept: "application/vnd.github+json",
        Authorization: "Bearer " + this.token,
        "X-GitHub-Api-Version": "2022-11-28",
        ...(init.headers ?? {}),
      },
    });
  }

  private read(url: string): Promise<Response> {
    return retryRead(() => this.request(url));
  }

  async listRepositoryIssues(owner: string, repo: string): Promise<unknown[]> {
    const result = await paginateLinkHeader<unknown>(
      `${API}/repos/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}/issues?state=all&per_page=100`,
      (url) => this.read(url),
    );
    return result.items;
  }

  async writeFile(input: {
    owner: string;
    repo: string;
    path: string;
    branch: string;
    content: string;
    message: string;
    operation: ProviderOperation;
  }): Promise<{ status: string; revision?: string; digest: string; detail: string }> {
    assertApprovedOperation(input.operation);
    const desiredDigest = sha256(input.content);
    const expectedTarget = `${input.owner}/${input.repo}:${input.path}`;
    if (input.operation.provider !== "github" || input.operation.target !== expectedTarget || input.operation.operation === "APPEND") {
      throw new Error("SCOPE_MISMATCH: GitHub operation must target the exact owner/repo/path.");
    }
    if (desiredDigest !== input.operation.contentDigest) {
      throw new Error("CONTENT_DIGEST_MISMATCH: payload does not match the approved content digest.");
    }
    const encodedPath = input.path.split("/").map(encodeURIComponent).join("/");
    const fileUrl = `${API}/repos/${encodeURIComponent(input.owner)}/${encodeURIComponent(input.repo)}/contents/${encodedPath}?ref=${encodeURIComponent(input.branch)}`;
    const currentResponse = await this.read(fileUrl);
    let current: { sha: string; content?: string } | null = null;
    if (currentResponse.status === 200) current = await currentResponse.json() as { sha: string; content?: string };
    else if (currentResponse.status !== 404) {
      return { status: "READ_FAILED", digest: desiredDigest, detail: "Unable to establish the provider base revision; no write attempted." };
    }

    const currentContent = current?.content ? Buffer.from(current.content.replace(/\s/g, ""), "base64").toString("utf8") : null;
    const decision = classifyCurrentState({
      currentRevision: current?.sha ?? null,
      expectedRevision: input.operation.expectedRevision,
      currentDigest: currentContent === null ? null : sha256(currentContent),
      desiredDigest,
    });
    if (decision === "ALREADY_APPLIED") {
      return { status: decision, revision: current?.sha, digest: desiredDigest, detail: "Exact target content already exists; duplicate write skipped." };
    }
    if (decision === "CONFLICT") {
      return { status: decision, revision: current?.sha, digest: desiredDigest, detail: "Provider revision differs from the approved base SHA; write rejected." };
    }
    if ((!current && input.operation.operation !== "CREATE") || (current && input.operation.operation !== "UPDATE")) {
      return { status: "CONFLICT", revision: current?.sha, digest: desiredDigest, detail: "Operation kind does not match whether the target file exists; CREATE and UPDATE cannot be interchanged." };
    }

    const lease = await acquireOperationLease(this.authority, input.operation);
    try {
      const payload = {
        message: input.message + " [IEWO:" + input.operation.idempotencyKey.slice(0, 16) + "]",
        content: Buffer.from(input.content, "utf8").toString("base64"),
        branch: input.branch,
        ...(current?.sha ? { sha: current.sha } : {}),
      };
      try {
        const writeResponse = await this.request(fileUrl, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        if (!writeResponse.ok) {
          if (writeResponse.status === 409 || writeResponse.status === 422) {
            const afterConflict = await this.read(fileUrl);
            if (afterConflict.ok) {
              const after = await afterConflict.json() as { sha: string; content?: string };
              const afterText = after.content ? Buffer.from(after.content.replace(/\s/g, ""), "base64").toString("utf8") : "";
              if (sha256(afterText) === desiredDigest) {
                return { status: "ALREADY_APPLIED", revision: after.sha, digest: desiredDigest, detail: "Retry/read-back found the expected content already committed." };
              }
              return { status: "CONFLICT", revision: after.sha, digest: desiredDigest, detail: "Concurrent provider change detected; no overwrite was attempted." };
            }
          }
          return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Write response was not definitive; perform provider read-back before retrying." };
        }
      } catch {
        const after = await this.read(fileUrl).catch(() => null);
        if (after?.ok) {
          const state = await after.json() as { sha: string; content?: string };
          const text = state.content ? Buffer.from(state.content.replace(/\s/g, ""), "base64").toString("utf8") : "";
          if (sha256(text) === desiredDigest) {
            return { status: "ALREADY_APPLIED", revision: state.sha, digest: desiredDigest, detail: "Write timed out but exact content was confirmed by read-back." };
          }
        }
        return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Transport failed and read-back did not prove the outcome. Do not blindly retry." };
      }

      const readBack = await this.read(fileUrl);
      if (!readBack.ok) {
        return { status: "OUTCOME_UNKNOWN", digest: desiredDigest, detail: "Write returned success but the subsequent provider read failed." };
      }
      const saved = await readBack.json() as { sha: string; content?: string };
      const savedText = saved.content ? Buffer.from(saved.content.replace(/\s/g, ""), "base64").toString("utf8") : "";
      if (sha256(savedText) !== desiredDigest) {
        return { status: "READ_BACK_MISMATCH", revision: saved.sha, digest: desiredDigest, detail: "Read-back content differs from the intended digest." };
      }
      return { status: "READ_BACK_VERIFIED", revision: saved.sha, digest: desiredDigest, detail: "GitHub content was read back and matched the expected digest." };
    } finally {
      await lease.release().catch(() => undefined);
    }
  }
}
