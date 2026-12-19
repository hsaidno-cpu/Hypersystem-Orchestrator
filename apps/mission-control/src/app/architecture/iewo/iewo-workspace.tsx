"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import ArchitectureWorkspace from "../architecture-workspace";

type Tab = "overview" | "architecture" | "workflow" | "providers" | "runner";

const initialWorkflow = {
  workflow_id: "iewo-local-workflow-001",
  state: "LOCAL_DRAFT",
  states: ["DRAFT", "REVIEW", "VERIFIED"],
  transitions: [
    { from: "DRAFT", to: "REVIEW", guard: "artifact_validated" },
    { from: "REVIEW", to: "VERIFIED", guard: "independent_verification_passed" },
  ],
  retry: { max_attempts: 2, backoff_ms: 1000 },
  failure_state: "BLOCKED",
  owner: "UNASSIGNED",
};

const tabs: Array<{ id: Tab; label: string }> = [
  { id: "overview", label: "Overview" },
  { id: "architecture", label: "Architecture graph" },
  { id: "workflow", label: "Workflow model" },
  { id: "providers", label: "Provider adapters" },
  { id: "runner", label: "Code runner" },
];

export default function IewoWorkspace() {
  const [tab, setTab] = useState<Tab>("overview");
  const [artifactTitle, setArtifactTitle] = useState("Untitled engineering artefact");
  const [artifactType, setArtifactType] = useState("ARCHITECTURE");
  const [artifactJson, setArtifactJson] = useState(JSON.stringify({
    artifact_id: "iewo-local-draft-001",
    artifact_type: "ARCHITECTURE",
    title: "Untitled engineering artefact",
    lifecycle_state: "LOCAL_DRAFT",
    source_of_truth: null,
    source_revision: null,
    content: {},
  }, null, 2));
  const [workflowJson, setWorkflowJson] = useState(JSON.stringify(initialWorkflow, null, 2));
  const [validation, setValidation] = useState("Draft changes remain local to this browser session.");
  const [language, setLanguage] = useState<"python" | "javascript">("python");
  const [code, setCode] = useState('print("IEWO isolated runner check")');
  const [timeoutMs, setTimeoutMs] = useState(10000);
  const [runnerResult, setRunnerResult] = useState("No code has been submitted.");
  const [running, setRunning] = useState(false);
  const [providerPlan, setProviderPlan] = useState("Provider adapters are implemented behind server-side credentials and exact operation scope. No remote mutation is enabled from this workspace.");
  const [provider, setProvider] = useState("github");
  const [target, setTarget] = useState("");

  const artifactPreview = useMemo(() => {
    try {
      const parsed = JSON.parse(artifactJson) as Record<string, unknown>;
      const errors: string[] = [];
      if (!String(parsed.artifact_id ?? "").trim()) errors.push("artifact_id is required");
      if (!String(parsed.artifact_type ?? "").trim()) errors.push("artifact_type is required");
      if (!String(parsed.title ?? "").trim()) errors.push("title is required");
      if (!("source_of_truth" in parsed)) errors.push("source_of_truth must be explicit");
      if (!("source_revision" in parsed)) errors.push("source_revision must be explicit");
      if (parsed.lifecycle_state && !["LOCAL_DRAFT", "PROPOSED"].includes(String(parsed.lifecycle_state))) {
        errors.push("Workspace editor only accepts LOCAL_DRAFT or PROPOSED");
      }
      return { valid: errors.length === 0, errors, parsed };
    } catch (error) {
      return { valid: false, errors: [error instanceof Error ? error.message : "Invalid JSON"], parsed: null };
    }
  }, [artifactJson]);

  function exportJson(name: string, value: unknown) {
    const blob = new Blob([JSON.stringify(value, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = name;
    anchor.click();
    URL.revokeObjectURL(url);
  }

  async function runCode() {
    setRunning(true);
    setRunnerResult("Checking server-side sandbox configuration…");
    try {
      const response = await fetch("/api/iewo/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ language, code, timeoutMs }),
      });
      const body = await response.json();
      setRunnerResult(JSON.stringify(body, null, 2));
    } catch (error) {
      setRunnerResult(error instanceof Error ? error.message : "Runner request failed.");
    } finally {
      setRunning(false);
    }
  }

  async function prepareProviderPlan() {
    if (!target.trim()) {
      setProviderPlan("Target ID/source locator is required. No source was read or changed.");
      return;
    }
    setProviderPlan(JSON.stringify({
      state: "PLAN_ONLY",
      provider,
      target: target.trim(),
      expectedRevisionRequired: true,
      operationIdempotency: "SHA-256(provider + target + operation + base revision + digest + Action ID + scope digest)",
      conflictPolicy: "Reject stale base; no global last-write-wins",
      readBack: "Required from the same provider after every write",
      remoteMutationPerformed: false,
    }, null, 2));
  }

  return (
    <main className="arch-shell iewo-shell">
      <header className="arch-topbar">
        <div>
          <div className="arch-eyebrow">HSO Mission Control · Specialist workspace v0.2.0</div>
          <h1>Interactive Engineering Workspace</h1>
          <p>Workspace engineering terpadu. Architecture graph memakai komponen Mission Control yang sama, bukan graph registry kedua.</p>
        </div>
        <div className="arch-top-actions">
          <span className="arch-local-flag">PROPOSED_SPECIALIST · NOT ACTIVE</span>
          <Link className="arch-button arch-button-muted" href="/architecture">Open original Architecture Workspace</Link>
          <Link className="arch-button arch-button-muted" href="/">Mission Control</Link>
        </div>
      </header>

      <div className="arch-truth-banner">
        <strong>Governance boundary.</strong> IEWO tidak masuk katalog 28 identitas, tidak memiliki dispatch capability, tidak memegang Action Ledger, tidak menyetujui, merge, deploy atau mengubah lifecycle HSO. Semua perubahan artefak di halaman ini adalah local draft sampai melalui source adapter dan proses HSO yang berwenang.
      </div>

      <nav className="iewo-tabs" aria-label="IEWO workspace sections">
        {tabs.map((item) => (
          <button key={item.id} type="button" className={tab === item.id ? "iewo-tab active" : "iewo-tab"} onClick={() => setTab(item.id)}>
            {item.label}
          </button>
        ))}
      </nav>

      {tab === "overview" && (
        <section className="iewo-overview-grid">
          <article className="iewo-card">
            <span className="arch-eyebrow">01 · ARTIFACTS</span>
            <h2>Architecture, interface and decision records</h2>
            <p>Artefak memiliki stable ID, tipe, revision, digest, source of truth, acceptance criteria dan evidence reference. Penyuntingan lokal tidak menulis ke provider.</p>
            <button className="arch-button" onClick={() => setTab("workflow")}>Open workbench</button>
          </article>
          <article className="iewo-card">
            <span className="arch-eyebrow">02 · STRUCTURE</span>
            <h2>3D component graph reuse</h2>
            <p>Graph menggunakan komponen Architecture Workspace existing: same node/edge model, scene renderer, editor and export contract.</p>
            <button className="arch-button" onClick={() => setTab("architecture")}>Open existing graph editor</button>
          </article>
          <article className="iewo-card">
            <span className="arch-eyebrow">03 · EXECUTION</span>
            <h2>One-shot isolated runner</h2>
            <p>Runner server-side memakai Vercel Sandbox dengan network deny, filesystem ephemeral, timeout dan output cap. Memerlukan konfigurasi host dan image yang di-pin.</p>
            <button className="arch-button" onClick={() => setTab("runner")}>Open code runner</button>
          </article>
          <article className="iewo-card">
            <span className="arch-eyebrow">04 · PROVIDERS</span>
            <h2>GitHub · Notion · Supabase</h2>
            <p>Adapter menyediakan pagination, stable idempotency, optimistic conflict detection dan exact provider read-back. Semua mutation tetap gated.</p>
            <button className="arch-button" onClick={() => setTab("providers")}>Inspect adapters</button>
          </article>
        </section>
      )}

      {tab === "architecture" && (
        <section className="iewo-architecture-wrap">
          <div className="iewo-local-note">The existing Mission Control ArchitectureWorkspace component is embedded below. Graph edits remain LOCAL_DRAFT.</div>
          <ArchitectureWorkspace />
        </section>
      )}

      {tab === "workflow" && (
        <section className="iewo-card iewo-editor">
          <div className="iewo-section-head">
            <div><span className="arch-eyebrow">WORKSPACE ARTIFACT</span><h2>Document & workflow editor</h2></div>
            <span className="iewo-state">LOCAL_DRAFT</span>
          </div>
          <div className="iewo-form-grid">
            <label>Title<input value={artifactTitle} onChange={(event) => setArtifactTitle(event.target.value)} /></label>
            <label>Artifact type<select value={artifactType} onChange={(event) => setArtifactType(event.target.value)}><option>ARCHITECTURE</option><option>COMPONENT_GRAPH</option><option>WORKFLOW</option><option>ADR</option><option>INTERFACE_CONTRACT</option></select></label>
          </div>
          <label>Artifact source (JSON)<textarea className="iewo-codearea" spellCheck={false} value={artifactJson} onChange={(event) => setArtifactJson(event.target.value)} /></label>
          <div className={artifactPreview.valid ? "iewo-validation good" : "iewo-validation bad"}>
            {artifactPreview.valid ? "Schema envelope checks passed. This is not provider acceptance." : artifactPreview.errors.join(" · ")}
          </div>
          <div className="iewo-section-head"><div><span className="arch-eyebrow">STATE MACHINE</span><h2>Workflow definition</h2></div><button className="arch-button" onClick={() => {
            try { JSON.parse(workflowJson); setValidation("Workflow JSON syntax passed; semantic transition verification remains separate."); }
            catch (error) { setValidation(error instanceof Error ? error.message : "Invalid workflow JSON"); }
          }}>Validate JSON</button></div>
          <label>Workflow model<textarea className="iewo-codearea" spellCheck={false} value={workflowJson} onChange={(event) => setWorkflowJson(event.target.value)} /></label>
          <p className="iewo-local-note">{validation}</p>
          <div className="iewo-actions">
            <button className="arch-button" onClick={() => exportJson("iewo-workspace-artifact.json", { title: artifactTitle, artifactType, ...artifactPreview.parsed as object })}>Export artifact</button>
            <button className="arch-button arch-button-muted" onClick={() => exportJson("iewo-workflow.json", JSON.parse(workflowJson))}>Export workflow</button>
          </div>
        </section>
      )}

      {tab === "providers" && (
        <section className="iewo-card iewo-editor">
          <div className="iewo-section-head"><div><span className="arch-eyebrow">SOURCE ADAPTERS</span><h2>Provider operations</h2></div><span className="iewo-state">WRITE GATED</span></div>
          <div className="iewo-provider-grid">
            <div><b>GitHub REST</b><span>Link-header pagination · blob-SHA compare · deterministic operation key · PUT idempotence by digest · GET read-back</span><small>Requires GITHUB_TOKEN on server and approved HSO action context.</small></div>
            <div><b>Notion API</b><span>Cursor pagination · operation marker · last_edited_time conflict detection · marker read-back</span><small>Notion has no atomic CAS. Must hold canonical HSO/HACP operation lease.</small></div>
            <div><b>Supabase / PostgREST</b><span>Range pagination · stable row key · revision-conditional PATCH · unique-key insert · exact row read-back</span><small>User-scoped token only. No service-role credential in browser or runner.</small></div>
          </div>
          <div className="iewo-form-grid">
            <label>Provider<select value={provider} onChange={(event) => setProvider(event.target.value)}><option value="github">GitHub</option><option value="notion">Notion</option><option value="supabase">Supabase / Postgres</option></select></label>
            <label>Source record / target<input value={target} onChange={(event) => setTarget(event.target.value)} placeholder="owner/repo:path · page_id · table/key" /></label>
          </div>
          <button className="arch-button" onClick={prepareProviderPlan}>Prepare non-mutating sync plan</button>
          <pre className="iewo-result">{providerPlan}</pre>
        </section>
      )}

      {tab === "runner" && (
        <section className="iewo-card iewo-editor">
          <div className="iewo-section-head"><div><span className="arch-eyebrow">CODE EXECUTION</span><h2>Isolated execution workspace</h2></div><span className="iewo-state">NETWORK DENY</span></div>
          <div className="iewo-form-grid">
            <label>Language<select value={language} onChange={(event) => setLanguage(event.target.value as "python" | "javascript")}><option value="python">Python 3</option><option value="javascript">Node.js</option></select></label>
            <label>Timeout<select value={timeoutMs} onChange={(event) => setTimeoutMs(Number(event.target.value))}><option value={5000}>5 seconds</option><option value={10000}>10 seconds</option><option value={15000}>15 seconds</option></select></label>
          </div>
          <label>Code<textarea className="iewo-codearea" spellCheck={false} value={code} onChange={(event) => setCode(event.target.value)} /></label>
          <div className="iewo-actions"><button className="arch-button arch-button-danger" disabled={running} onClick={runCode}>{running ? "Running…" : "Run in disposable sandbox"}</button><span className="iewo-local-note">No secrets are passed to the sandbox. Output is truncated to 12,000 chars.</span></div>
          <pre className="iewo-result">{runnerResult}</pre>
        </section>
      )}

      <footer className="iewo-footer">
        <span>IEWO 0.2.0 · HSO Mission Control</span>
        <span>PROPOSED_SPECIALIST · NOT IN CATALOG · NO DISPATCH · NOT ACTIVE</span>
      </footer>
    </main>
  );
}
