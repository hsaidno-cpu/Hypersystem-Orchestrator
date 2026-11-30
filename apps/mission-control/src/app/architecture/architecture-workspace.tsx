"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useMemo, useState } from "react";
import { ARCHITECTURE_LEVELS, GRID_SIZE, getVisibleGraph, snapCoordinate } from "@/lib/architecture/model";
import type { ArchitectureEdge, ArchitectureGraph, ArchitectureLevel, ArchitectureNode, ArchitectureNodeKind } from "@/lib/architecture/model";
import { sourceArchitectureGraph } from "@/lib/architecture/source-graph";

const Scene = dynamic(() => import("./architecture-scene"), {
  ssr: false,
  loading: () => <div className="arch-loading">Loading 3D scene…</div>,
});
const PALETTE: { kind: ArchitectureNodeKind; label: string }[] = [
  { kind: "PLUGIN", label: "Plugin" },
  { kind: "SERVICE", label: "Service" },
  { kind: "DATA", label: "Data" },
  { kind: "CONTRACT", label: "Contract" },
];
const STATUSES: ArchitectureNode["status"][] = ["VERIFIED", "IN_PROGRESS", "DEGRADED", "BLOCKED", "UNKNOWN"];
const statusClass = (status: ArchitectureNode["status"]) => "arch-status arch-status-" + status.toLowerCase();

export default function ArchitectureWorkspace({ initialGraph = sourceArchitectureGraph }: { initialGraph?: ArchitectureGraph } = {}) {
  const [nodes, setNodes] = useState<ArchitectureNode[]>(() => initialGraph.nodes);
  const [edges, setEdges] = useState<ArchitectureEdge[]>(() => initialGraph.edges);
  const [level, setLevel] = useState<ArchitectureLevel>(2);
  const [selectedId, setSelectedId] = useState<string | null>("hso");
  const [connectFrom, setConnectFrom] = useState<string | null>(null);
  const [message, setMessage] = useState("Source snapshot. Semua status runtime tetap UNKNOWN; perubahan hanya lokal.");
  const graph = useMemo(
    () => ({ ...initialGraph, nodes, edges }),
    [initialGraph, nodes, edges],
  );
  const visible = useMemo(() => getVisibleGraph(graph, level), [graph, level]);
  const selected = nodes.find((node) => node.id === selectedId) ?? null;
  const childCount = selected ? nodes.filter((node) => node.parent_id === selected.id).length : 0;
  const related = selected ? edges.filter((edge) => edge.from === selected.id || edge.to === selected.id).length : 0;
  const canDelete = selected?.source.state === "LOCAL_DRAFT" && childCount === 0;
  const canAddChild = !!selected && selected.level < 3;
  const pluginCount = nodes.filter((node) => node.kind === "PLUGIN").length;
  const repositoryCount = nodes.filter((node) => node.kind === "REPOSITORY").length;
  const integrationCount = nodes.filter((node) => node.id.startsWith("contract-int-")).length;
  const sourceCommit = graph.snapshot.source_commit?.slice(0, 12) ?? "unknown";

  function selectNode(id: string) {
    if (!id) {
      setSelectedId(null);
      return;
    }
    if (connectFrom) {
      if (id === connectFrom) {
        setMessage("Pilih blok tujuan yang berbeda.");
        return;
      }
      const exists = edges.some((edge) => edge.from === connectFrom && edge.to === id && edge.kind === "RELATED_TO");
      if (!exists) {
        setEdges((current) => [
          ...current,
          {
            id: "draft-edge-" + crypto.randomUUID(),
            from: connectFrom,
            to: id,
            kind: "RELATED_TO",
            evidence_status: "UNKNOWN",
            evidence_ref: null,
          },
        ]);
      }
      setMessage(exists ? "Relasi sudah ada di draft." : "Relasi lokal dibuat, bukan dependency resmi.");
      setConnectFrom(null);
    }
    setSelectedId(id);
  }

  function addBlock(kind: ArchitectureNodeKind, label: string) {
    if (!canAddChild || !selected) {
      setMessage("Pilih container dengan level L0–L2 sebelum menambahkan blok.");
      return;
    }
    const parent = selected;
    const count = nodes.filter((node) => node.parent_id === parent.id).length;
    const nextLevel = Math.min(3, parent.level + 1) as ArchitectureLevel;
    const id = "draft-" + crypto.randomUUID();
    const node: ArchitectureNode = {
      id,
      label: label + " " + (count + 1),
      kind,
      level: nextLevel,
      parent_id: parent.id,
      position: {
        x: snapCoordinate(parent.position.x + (count + 1) * GRID_SIZE),
        y: 0.5 + nextLevel,
        z: snapCoordinate(parent.position.z + GRID_SIZE),
      },
      status: "UNKNOWN",
      summary: "Local draft; source, owner, dependency contract and evidence are not assigned.",
      source: { state: "LOCAL_DRAFT", ref: null },
      evidence_ref: null,
      attributes: { lifecycle: "LOCAL_DRAFT" },
    };
    setNodes((current) => [...current, node]);
    setEdges((current) => [
      ...current,
      {
        id: "draft-edge-" + crypto.randomUUID(),
        from: parent.id,
        to: id,
        kind: "CONTAINS",
        evidence_status: "UNKNOWN",
        evidence_ref: null,
      },
    ]);
    setSelectedId(id);
    setLevel((current) => Math.max(current, nextLevel) as ArchitectureLevel);
    setMessage(node.label + " ditambahkan sebagai local draft.");
  }

  function move(dx: number, dz: number) {
    if (!selected) return;
    const movingIds = new Set<string>([selected.id]);
    let changed = true;
    while (changed) {
      changed = false;
      for (const node of nodes) {
        if (node.parent_id && movingIds.has(node.parent_id) && !movingIds.has(node.id)) {
          movingIds.add(node.id);
          changed = true;
        }
      }
    }
    setNodes((current) => current.map((node) => (
      movingIds.has(node.id)
        ? {
            ...node,
            position: {
              ...node.position,
              x: snapCoordinate(node.position.x + dx),
              z: snapCoordinate(node.position.z + dz),
            },
          }
        : node
    )));
    setMessage("Blok dan seluruh turunannya digeser bersama pada grid " + GRID_SIZE + "u.");
  }

  function removeDraft() {
    if (!selected || !canDelete) return;
    setNodes((current) => current.filter((node) => node.id !== selected.id));
    setEdges((current) => current.filter((edge) => edge.from !== selected.id && edge.to !== selected.id));
    setSelectedId(selected.parent_id);
    setMessage("Draft dihapus. Node katalog tetap terkunci.");
  }

  function reset() {
    setNodes(initialGraph.nodes);
    setEdges(initialGraph.edges);
    setLevel(2);
    setSelectedId("hso");
    setConnectFrom(null);
    setMessage("Snapshot awal dipulihkan. Backend dan source of truth tidak berubah.");
  }

  function exportJSON() {
    const blob = new Blob([JSON.stringify(graph, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "hso-360-local-draft.json";
    anchor.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return (
    <main className="arch-shell">
      <header className="arch-topbar">
        <div>
          <div className="arch-eyebrow">HSO 360° Architecture Observatory</div>
          <h1>Lightweight 3D Rendering Core</h1>
          <p>Susun arsitektur sebagai semantic LEGO. Setiap blok memiliki identitas, sumber, dan hubungan yang bisa diperiksa.</p>
        </div>
        <div className="arch-top-actions">
          <span className="arch-local-flag">SOURCE SNAPSHOT · NOT LIVE</span>
          <a className="arch-button arch-button-muted" href="/">Mission Control</a>
        </div>
      </header>

      <div className="arch-truth-banner">
        <strong>Snapshot registry, bukan telemetri runtime.</strong>{" "}
        {pluginCount} identitas plugin · {repositoryCount} repository eksternal · {integrationCount} kontrak/handoff terdaftar · sumber katalog <code>{sourceCommit}</code>. Semua status operasional tetap UNKNOWN; koneksi registry tidak membuktikan instalasi, host authorization, invocation atau kesehatan runtime.
      </div>

      <section className="arch-toolbar">
        <div className="arch-depth-control">
          <span>LOD</span>
          {ARCHITECTURE_LEVELS.map((candidate) => (
            <button key={candidate} type="button" className={level === candidate ? "arch-chip active" : "arch-chip"} onClick={() => setLevel(candidate)} aria-pressed={level === candidate}>
              L{candidate}
            </button>
          ))}
          <small>{visible.nodes.length}/{nodes.length} objek</small>
        </div>
        <div className="arch-toolbar-actions">
          <button type="button" className={connectFrom ? "arch-button active" : "arch-button"} disabled={!selected && !connectFrom} onClick={() => { setConnectFrom(connectFrom ? null : selected?.id ?? null); setMessage(connectFrom ? "Koneksi dibatalkan." : "Pilih blok target pada scene atau daftar."); }}>
            {connectFrom ? "Batal koneksi" : "＋ Hubungkan"}
          </button>
          <button type="button" className="arch-button arch-button-muted" onClick={exportJSON}>Ekspor JSON</button>
          <button type="button" className="arch-button arch-button-muted" onClick={reset}>Reset</button>
        </div>
      </section>

      <div className="arch-workbench">
        <aside className="arch-panel arch-left-panel">
          <div className="arch-panel-heading">
            <div><span className="arch-eyebrow">01 · Build</span><h2>Block palette</h2></div>
            <span className="arch-small-count">{nodes.length} node</span>
          </div>
          <p className="arch-help">Tambah blok di bawah container terpilih. Blok baru menjadi UNKNOWN / LOCAL_DRAFT dan tidak mengubah registry.</p>
          <div className="arch-palette-grid">
            {PALETTE.map((item) => (
              <button key={item.kind} type="button" className="arch-palette-item" disabled={!canAddChild} onClick={() => addBlock(item.kind, item.label)}>
                <span className={"arch-brick-icon brick-" + item.kind.toLowerCase()}><i/><i/></span>{item.label}<b>＋</b>
              </button>
            ))}
          </div>
          {!canAddChild && <p className="arch-locked-note">Pilih blok L0–L2 untuk menambah child block.</p>}
          <div className="arch-separator"/>
          <div className="arch-panel-heading"><div><span className="arch-eyebrow">02 · Hierarchy</span><h2>Object stack</h2></div></div>
          <div className="arch-object-list">
            {visible.nodes.map((node) => (
              <button key={node.id} type="button" className={selectedId === node.id ? "arch-object-row selected" : "arch-object-row"} onClick={() => selectNode(node.id)}>
                <span className="arch-tree-indent" style={{ paddingLeft: (node.level * 12) + "px" }}>
                  <i className={"arch-tree-dot dot-" + node.status.toLowerCase()}/><span className="arch-object-label">{node.label}</span>
                </span>
                <span className="arch-level-tag">L{node.level}</span>
              </button>
            ))}
          </div>
          <div className="arch-separator"/>
          <div className="arch-panel-heading"><div><span className="arch-eyebrow">03 · Evidence</span><h2>Truth legend</h2></div></div>
          <div className="arch-legend">
            {STATUSES.map((status) => <span key={status}><i className={"arch-tree-dot dot-" + status.toLowerCase()}/>{status.replaceAll("_", " ")}</span>)}
          </div>
          <p className="arch-help">Warna bata 3D menunjukkan jenis objek saat status UNKNOWN. Status di inspector menunjukkan kondisi yang benar-benar memiliki evidence.</p>
        </aside>

        <section className="arch-viewer-panel">
          <div className="arch-viewer-head">
            <div><span className="arch-eyebrow">Spatial graph</span><strong>Architecture workspace</strong></div>
            <div className="arch-viewer-controls"><span>Drag: orbit · Scroll: zoom · Right-drag: pan</span><span>Snap: {GRID_SIZE}u</span></div>
          </div>
          <div className="arch-scene-wrap">
            <Suspense fallback={<div className="arch-loading">Loading 3D scene…</div>}>
              <Scene nodes={visible.nodes} edges={visible.edges} selectedId={selectedId} onSelect={selectNode}/>
            </Suspense>
          </div>
          <div className="arch-scene-footer">
            <span><i className="arch-tree-dot dot-unknown"/> Registry-backed identities · runtime UNKNOWN</span>
            <span>{visible.edges.length} relasi · {visible.nodes.length} instanced bricks</span>
          </div>
          <div className="arch-message" role="status">{message}</div>
        </section>

        <aside className="arch-panel arch-inspector-panel">
          <div className="arch-panel-heading"><div><span className="arch-eyebrow">04 · Inspect</span><h2>Brick inspector</h2></div></div>
          {selected ? (
            <>
              <div className="arch-inspector-title">
                <span className="arch-kind-tag">{selected.kind}</span>
                <h3>{selected.label}</h3>
                <span className={statusClass(selected.status)}>{selected.status.replaceAll("_", " ")}</span>
              </div>
              <p className="arch-inspector-summary">{selected.summary}</p>
              <dl className="arch-metadata">
                <div><dt>Node ID</dt><dd>{selected.id}</dd></div>
                <div><dt>Layer / Parent</dt><dd>L{selected.level} · {selected.parent_id ?? "ROOT"}</dd></div>
                <div><dt>Position</dt><dd>{selected.position.x}, {selected.position.y}, {selected.position.z}</dd></div>
                <div><dt>Source</dt><dd>{selected.source.state} · {selected.source.ref ?? "not linked"}</dd></div>
                <div><dt>Evidence / relations</dt><dd>{selected.evidence_ref ?? "none"} · {related}</dd></div>
              </dl>
              {selected.attributes && Object.keys(selected.attributes).length > 0 && (
                <>
                  <div className="arch-separator"/>
                  <div className="arch-inspector-section-title">Registry facts</div>
                  <dl className="arch-metadata">
                    {Object.entries(selected.attributes).slice(0, 12).map(([key, value]) => (
                      <div key={key}><dt>{key.replaceAll("_", " ")}</dt><dd>{value === null ? "not recorded" : String(value)}</dd></div>
                    ))}
                  </dl>
                </>
              )}
              <div className="arch-separator"/>
              <div className="arch-inspector-section-title">Snap placement · {GRID_SIZE}u · descendant-aware</div>
              <div className="arch-nudge-grid">
                <span/><button type="button" onClick={() => move(0, -GRID_SIZE)} aria-label="Move north">↑</button><span/>
                <button type="button" onClick={() => move(-GRID_SIZE, 0)} aria-label="Move west">←</button><button type="button" disabled>•</button><button type="button" onClick={() => move(GRID_SIZE, 0)} aria-label="Move east">→</button>
                <span/><button type="button" onClick={() => move(0, GRID_SIZE)} aria-label="Move south">↓</button><span/>
              </div>
              <div className="arch-inspector-actions"><button type="button" className="arch-button arch-button-danger" disabled={!canDelete} onClick={removeDraft}>Hapus local draft</button></div>
              {!canDelete && <p className="arch-locked-note">Node katalog/reference dikunci. Hanya draft lokal tanpa child yang dapat dihapus.</p>}
            </>
          ) : <div className="arch-inspector-empty">Pilih satu blok untuk melihat metadata.</div>}
        </aside>
      </div>

      <footer className="arch-bottom-note">
        <span>Progressive LOD · Instanced geometry · On-demand frames · L0–L3</span>
        <span>Source snapshot · Local edits only · No backend mutation</span>
      </footer>
    </main>
  );
}
