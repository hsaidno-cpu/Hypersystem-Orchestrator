"use client";

import { useCallback, useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import ArchitectureScene from "@/app/architecture/architecture-scene";
import type { ArchitectureEdge, ArchitectureGraph, ArchitectureNode } from "@/lib/architecture/model";

type MetricSet = {
  count: number;
  p50: number | null;
  p95: number | null;
  max: number | null;
};

type BenchmarkReport = {
  workload: { nodes: number; edges: number; levels: Record<string, number> };
  graphics: {
    webgl: boolean;
    renderer: string | null;
    drawCalls: number | null;
    geometries: number | null;
    textures: number | null;
    frameIntervalMs: MetricSet;
    frameRateFromP95: number | null;
    renderSubmitMs: MetricSet;
    firstFrameMs: number | null;
  };
  device: {
    userAgent: string;
    hardwareConcurrency: number;
    deviceMemoryGb: number | null;
    viewport: { width: number; height: number; devicePixelRatio: number };
  };
  method: {
    frameInterval: "R3F useFrame delta while interaction is active";
    renderSubmit: "Synchronous WebGLRenderer.render JavaScript submission duration; excludes asynchronous GPU completion";
  };
};

declare global {
  interface Window {
    __HSO_BENCHMARK__?: { report: () => BenchmarkReport };
  }
}

function percentile(values: number[], p: number): number | null {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const index = Math.min(sorted.length - 1, Math.ceil((p / 100) * sorted.length) - 1);
  return Number(sorted[index].toFixed(3));
}

function metricSet(values: number[]): MetricSet {
  return {
    count: values.length,
    p50: percentile(values, 50),
    p95: percentile(values, 95),
    max: values.length ? Number(Math.max(...values).toFixed(3)) : null,
  };
}

export function build500NodeWorkload() {
  const nodes: ArchitectureNode[] = [];
  const edges: ArchitectureEdge[] = [];
  const root: ArchitectureNode = {
    id: "bench-platform",
    label: "HSO Platform",
    kind: "PLATFORM",
    level: 0,
    parent_id: null,
    position: { x: 0, y: 0.7, z: 0 },
    status: "UNKNOWN",
    summary: "Synthetic benchmark root.",
    source: { state: "NOT_LINKED", ref: null },
    evidence_ref: null,
  };
  nodes.push(root);

  const domains = ["plugins", "services", "data", "governance"].map((name, index) => {
    const node: ArchitectureNode = {
      id: "bench-domain-" + name,
      label: "Domain " + name,
      kind: "DOMAIN",
      level: 1,
      parent_id: root.id,
      position: { x: (index - 1.5) * 12, y: 1.2, z: 0 },
      status: "UNKNOWN",
      summary: "Synthetic benchmark domain.",
      source: { state: "NOT_LINKED", ref: null },
      evidence_ref: null,
    };
    nodes.push(node);
    edges.push({
      id: "bench-contains-root-" + index,
      from: root.id,
      to: node.id,
      kind: "CONTAINS",
      evidence_status: "UNKNOWN",
      evidence_ref: null,
    });
    return node;
  });

  const kinds: ArchitectureNode["kind"][] = ["PLUGIN", "SERVICE", "DATA", "POLICY"];
  for (let i = 0; i < 360; i += 1) {
    const column = i % 30;
    const row = Math.floor(i / 30);
    const parent = domains[i % domains.length];
    const node: ArchitectureNode = {
      id: "bench-object-" + String(i + 1).padStart(3, "0"),
      label: "Object " + String(i + 1).padStart(3, "0"),
      kind: kinds[i % kinds.length],
      level: 2,
      parent_id: parent.id,
      position: {
        x: (column - 15) * 2.2,
        y: 1.1 + (i % 3) * 0.18,
        z: (row - 5.5) * 2.2,
      },
      status: "UNKNOWN",
      summary: "Synthetic L2 node used only for browser performance measurement.",
      source: { state: "NOT_LINKED", ref: null },
      evidence_ref: null,
      attributes: { benchmark: true, workload_index: i },
    };
    nodes.push(node);
    edges.push({
      id: "bench-contains-object-" + i,
      from: parent.id,
      to: node.id,
      kind: "CONTAINS",
      evidence_status: "UNKNOWN",
      evidence_ref: null,
    });
  }

  for (let i = 0; i < 135; i += 1) {
    const parent = nodes[5 + (i * 2) % 360];
    const node: ArchitectureNode = {
      id: "bench-contract-" + String(i + 1).padStart(3, "0"),
      label: "Contract " + String(i + 1).padStart(3, "0"),
      kind: "CONTRACT",
      level: 3,
      parent_id: parent.id,
      position: {
        x: parent.position.x + ((i % 3) - 1) * 0.7,
        y: 2.2,
        z: parent.position.z + 0.8,
      },
      status: "UNKNOWN",
      summary: "Synthetic L3 contract node used only for browser performance measurement.",
      source: { state: "NOT_LINKED", ref: null },
      evidence_ref: null,
    };
    nodes.push(node);
    edges.push({
      id: "bench-contains-contract-" + i,
      from: parent.id,
      to: node.id,
      kind: "CONTAINS",
      evidence_status: "UNKNOWN",
      evidence_ref: null,
    });
  }

  for (let i = 0; i < 351; i += 1) {
    const from = nodes[5 + (i * 11) % 495];
    let to = nodes[5 + (i * 17 + 23) % 495];
    if (from.id === to.id) to = nodes[5 + ((i + 1) * 17 + 23) % 495];
    edges.push({
      id: "bench-related-" + i,
      from: from.id,
      to: to.id,
      kind: "RELATED_TO",
      evidence_status: "UNKNOWN",
      evidence_ref: null,
    });
  }

  const graph: ArchitectureGraph = {
    schema_version: "1.0.0",
    graph_id: "hso-360-benchmark-500",
    snapshot: {
      mode: "DEMO_FIXTURE",
      authoritative: false,
      captured_at: null,
      source_commit: null,
      note: "Deterministic synthetic 500-node / 850-edge browser benchmark fixture; not production data.",
    },
    nodes,
    edges,
  };
  return { nodes, edges, graph };
}

export default function ArchitectureBenchmark() {
  const workload = useMemo(build500NodeWorkload, []);
  const frames = useRef<number[]>([]);
  const renderSubmit = useRef<number[]>([]);
  const startedAt = useRef(performance.now());
  const firstFrame = useRef<number | null>(null);
  const renderer = useRef<THREE.WebGLRenderer | null>(null);

  const onFrame = useCallback((sample: { deltaMs: number; elapsedMs: number }) => {
    if (firstFrame.current === null) firstFrame.current = performance.now() - startedAt.current;
    if (sample.deltaMs > 0 && frames.current.length < 5000) frames.current.push(sample.deltaMs);
  }, []);

  const onRendererCreated = useCallback((instance: THREE.WebGLRenderer) => {
    renderer.current = instance;
    const originalRender = instance.render.bind(instance);
    instance.render = ((scene: THREE.Scene, camera: THREE.Camera) => {
      const begin = performance.now();
      const result = originalRender(scene, camera);
      const duration = performance.now() - begin;
      if (renderSubmit.current.length < 5000) renderSubmit.current.push(duration);
      return result;
    }) as THREE.WebGLRenderer["render"];
  }, []);

  const report = useCallback((): BenchmarkReport => {
    const gl = renderer.current?.getContext();
    const debugInfo = gl?.getExtension("WEBGL_debug_renderer_info") as
      | { UNMASKED_RENDERER_WEBGL: number }
      | null;
    const rendererName = gl
      ? String(gl.getParameter(debugInfo?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER))
      : null;
    const frameMetrics = metricSet(frames.current);
    const deviceMemory = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? null;
    return {
      workload: {
        nodes: workload.nodes.length,
        edges: workload.edges.length,
        levels: {
          L0: workload.nodes.filter((node) => node.level === 0).length,
          L1: workload.nodes.filter((node) => node.level === 1).length,
          L2: workload.nodes.filter((node) => node.level === 2).length,
          L3: workload.nodes.filter((node) => node.level === 3).length,
        },
      },
      graphics: {
        webgl: !!renderer.current,
        renderer: rendererName,
        drawCalls: renderer.current?.info.render.calls ?? null,
        geometries: renderer.current?.info.memory.geometries ?? null,
        textures: renderer.current?.info.memory.textures ?? null,
        frameIntervalMs: frameMetrics,
        frameRateFromP95: frameMetrics.p95 ? Number((1000 / frameMetrics.p95).toFixed(2)) : null,
        renderSubmitMs: metricSet(renderSubmit.current),
        firstFrameMs: firstFrame.current === null ? null : Number(firstFrame.current.toFixed(2)),
      },
      device: {
        userAgent: navigator.userAgent,
        hardwareConcurrency: navigator.hardwareConcurrency,
        deviceMemoryGb: deviceMemory,
        viewport: { width: window.innerWidth, height: window.innerHeight, devicePixelRatio: window.devicePixelRatio },
      },
      method: {
        frameInterval: "R3F useFrame delta while interaction is active",
        renderSubmit: "Synchronous WebGLRenderer.render JavaScript submission duration; excludes asynchronous GPU completion",
      },
    };
  }, [workload]);

  useEffect(() => {
    window.__HSO_BENCHMARK__ = { report };
    return () => {
      delete window.__HSO_BENCHMARK__;
      renderer.current = null;
    };
  }, [report]);

  return (
    <main style={{ minHeight: "100vh", padding: 16, color: "#e5edf8", background: "#07101c" }}>
      <h1 style={{ margin: "0 0 8px", fontSize: 22 }}>HSO 360° · 500-node benchmark</h1>
      <p style={{ margin: "0 0 12px", color: "#9eb0c7", fontSize: 12 }}>
        Synthetic topology: 1 platform · 4 domains · 360 L2 objects · 135 L3 contracts · 850 edges.
        Drag the scene to collect demand-render frame intervals.
      </p>
      <div style={{ height: "min(76vh, 760px)", minHeight: 560, border: "1px solid #293a53", borderRadius: 12, overflow: "hidden" }}>
        <ArchitectureScene
          nodes={workload.nodes}
          edges={workload.edges}
          selectedId="bench-platform"
          onSelect={() => undefined}
          onFrame={onFrame}
          onRendererCreated={onRendererCreated}
        />
      </div>
      <pre data-testid="benchmark-summary" style={{ marginTop: 12, padding: 10, background: "#101d30", fontSize: 10, whiteSpace: "pre-wrap" }}>
        {JSON.stringify({ nodes: workload.nodes.length, edges: workload.edges.length, levels: workload.nodes.reduce<Record<string, number>>((all, node) => ({ ...all, [node.level]: (all[node.level] ?? 0) + 1 }), {}) }, null, 2)}
      </pre>
    </main>
  );
}
