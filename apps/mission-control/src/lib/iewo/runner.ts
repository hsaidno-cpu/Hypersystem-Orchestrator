import { Sandbox } from "@vercel/sandbox";
import { createHash } from "node:crypto";

export type RunnerLanguage = "python" | "javascript";
export interface RunnerResult {
  status: "EXECUTED" | "RUNNER_NOT_CONFIGURED" | "RUNNER_FAILED";
  language: RunnerLanguage;
  stdout?: string;
  stderr?: string;
  exitCode?: number;
  inputDigest: string;
  durationMs?: number;
  detail: string;
}

const MAX_CODE_BYTES = 64 * 1024;
const MAX_OUTPUT_CHARS = 12_000;
const MAX_TIMEOUT_MS = 15_000;

function configReady(): boolean {
  const image = process.env.IEWO_SANDBOX_IMAGE ?? "";
  return Boolean(
    process.env.VERCEL_TOKEN &&
    process.env.VERCEL_TEAM_ID &&
    process.env.VERCEL_PROJECT_ID &&
    /^.+@sha256:[a-f0-9]{64}$/i.test(image),
  );
}

function clipped(value: string): string {
  return value.length > MAX_OUTPUT_CHARS
    ? value.slice(0, MAX_OUTPUT_CHARS) + "\n[output truncated]"
    : value;
}

export async function runInIsolatedSandbox(input: {
  language: RunnerLanguage;
  code: string;
  timeoutMs?: number;
}): Promise<RunnerResult> {
  const inputDigest = createHash("sha256").update(input.code, "utf8").digest("hex");
  if (Buffer.byteLength(input.code, "utf8") > MAX_CODE_BYTES) {
    return { status: "RUNNER_FAILED", language: input.language, inputDigest, detail: "Code exceeds the 64 KiB input limit." };
  }
  if (!input.code.trim()) {
    return { status: "RUNNER_FAILED", language: input.language, inputDigest, detail: "No code supplied." };
  }
  if (!configReady()) {
    return {
      status: "RUNNER_NOT_CONFIGURED",
      language: input.language,
      inputDigest,
      detail: "Vercel Sandbox credentials, project ID and a digest-pinned image are not configured. No code was executed.",
    };
  }

  const timeoutMs = Math.min(Math.max(input.timeoutMs ?? 10_000, 1_000), MAX_TIMEOUT_MS);
  const started = Date.now();
  let sandbox: Sandbox | null = null;
  try {
    sandbox = await Sandbox.create({
      token: process.env.VERCEL_TOKEN,
      teamId: process.env.VERCEL_TEAM_ID,
      projectId: process.env.VERCEL_PROJECT_ID,
      image: process.env.IEWO_SANDBOX_IMAGE,
      timeout: timeoutMs + 20_000,
      persistent: false,
      networkPolicy: "deny-all",
      resources: { vcpus: 1 },
    });

    const file = input.language === "python" ? "iewo-main.py" : "iewo-main.mjs";
    await sandbox.writeFiles([{ path: file, content: Buffer.from(input.code, "utf8") }]);
    const command = input.language === "python"
      ? await sandbox.runCommand("python3", ["-I", file], { timeoutMs })
      : await sandbox.runCommand("node", ["--disable-proto=throw", file], { timeoutMs });
    const [stdout, stderr] = await Promise.all([command.stdout(), command.stderr()]);
    return {
      status: "EXECUTED",
      language: input.language,
      stdout: clipped(stdout),
      stderr: clipped(stderr),
      exitCode: command.exitCode,
      inputDigest,
      durationMs: Date.now() - started,
      detail: command.exitCode === 0
        ? "Code executed in a disposable microVM with outbound network denied."
        : "Execution returned a non-zero exit code; this is a test result, not an acceptance decision.",
    };
  } catch (error) {
    return {
      status: "RUNNER_FAILED",
      language: input.language,
      inputDigest,
      durationMs: Date.now() - started,
      detail: error instanceof Error ? error.message : "Isolated runner failed.",
    };
  } finally {
    if (sandbox) await sandbox.stop().catch(() => undefined);
  }
}
