import { App } from "@modelcontextprotocol/ext-apps";

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const root = $("iewo-root");
const app = new App({ name: "Interactive Engineering Workspace", version: "0.2.0" });

function show(id: string, value: unknown) {
  const target = $(id);
  target.textContent = typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

function errorText(error: unknown) {
  return error instanceof Error ? error.message : String(error);
}

function parseDraft(): Record<string, unknown> {
  const parsed: unknown = JSON.parse($<HTMLTextAreaElement>("artifact-json").value);
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
    throw new Error("Artefact draft must be a JSON object.");
  }
  return parsed as Record<string, unknown>;
}

function setConnection(text: string, ready: boolean) {
  show("connection", text);
  $("iewo-root").setAttribute("data-host-connected", String(ready));
}

document.querySelectorAll<HTMLButtonElement>("[data-tab]").forEach((button) => {
  button.addEventListener("click", () => {
    const name = button.dataset.tab;
    document.querySelectorAll(".tab").forEach((node) => node.classList.toggle("active", node === button));
    document.querySelectorAll(".panel").forEach((node) => node.classList.toggle("active", node.getAttribute("data-panel") === name));
  });
});

$("validate").addEventListener("click", async () => {
  try {
    const result = await app.callServerTool({ name: "iewo_validate_artifact", arguments: { artifact: parseDraft() } });
    show("artifact-result", result);
  } catch (error) {
    show("artifact-result", errorText(error));
  }
});

$("export-draft").addEventListener("click", () => {
  try {
    const blob = new Blob([JSON.stringify(parseDraft(), null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "iewo-local-draft.json";
    anchor.click();
    URL.revokeObjectURL(url);
  } catch (error) {
    show("artifact-result", errorText(error));
  }
});

$("provider-plan").addEventListener("click", async () => {
  try {
    const result = await app.callServerTool({
      name: "iewo_prepare_provider_plan",
      arguments: {
        provider: $<HTMLSelectElement>("provider").value,
        target: $<HTMLInputElement>("provider-target").value.trim(),
        expectedRevision: $<HTMLInputElement>("provider-revision").value.trim() || null,
      },
    });
    show("provider-result", result);
  } catch (error) {
    show("provider-result", errorText(error));
  }
});

$("run-code").addEventListener("click", async () => {
  show("code-result", "Requesting one-shot isolated runner…");
  try {
    const result = await app.callServerTool({
      name: "iewo_run_bounded_code",
      arguments: {
        language: $<HTMLSelectElement>("code-language").value,
        code: $<HTMLTextAreaElement>("code-input").value,
        timeoutMs: Number($<HTMLSelectElement>("code-timeout").value),
      },
    });
    show("code-result", result);
  } catch (error) {
    show("code-result", errorText(error));
  }
});

app.ontoolresult = (result) => {
  const textPart = result.content?.find((item) => item.type === "text");
  if (textPart?.text) {
    try {
      const data = JSON.parse(textPart.text) as { status?: string };
      if (data.status) show("disposition", data.status);
    } catch {
      // Tool-specific results are rendered by the action that requested them.
    }
  }
};

app.connect()
  .then(async () => {
    setConnection("Connected to an MCP Apps host", true);
    try {
      const result = await app.callServerTool({ name: "iewo_workspace_status", arguments: {} });
      const textPart = result.content?.find((item) => item.type === "text");
      if (textPart?.text) {
        const data = JSON.parse(textPart.text) as { providers?: Array<{ id: string; state: string; detail: string }> };
        const list = $("provider-list");
        list.innerHTML = "";
        for (const provider of data.providers ?? []) {
          const item = document.createElement("div");
          item.className = "provider-row";
          const name = document.createElement("strong");
          name.textContent = provider.id;
          const state = document.createElement("span");
          state.textContent = provider.state;
          const detail = document.createElement("small");
          detail.textContent = provider.detail;
          item.append(name, state, detail);
          list.append(item);
        }
      }
    } catch (error) {
      setConnection("Host connected; initial status read failed: " + errorText(error), false);
    }
  })
  .catch((error: unknown) => setConnection("Not embedded in a compatible MCP Apps host: " + errorText(error), false));

root.setAttribute("data-iewo-version", "0.2.0");
