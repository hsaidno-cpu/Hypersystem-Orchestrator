"use client";

import { Canvas, useFrame, useThree } from "@react-three/fiber";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { useEffect, useMemo, useRef, useState } from "react";
import type { ArchitectureEdge, ArchitectureLevel, ArchitectureNode, ArchitectureNodeKind } from "@/lib/architecture/model";

const STATUS_COLOR: Record<ArchitectureNode["status"], string> = {
  VERIFIED: "#40c99a",
  IN_PROGRESS: "#61a7ff",
  DEGRADED: "#e8b45a",
  BLOCKED: "#ef7181",
  UNKNOWN: "#73849c",
};

const KIND_COLOR: Record<ArchitectureNodeKind, string> = {
  PLATFORM: "#8ca8ce",
  DOMAIN: "#8b9dc2",
  REPOSITORY: "#6e91aa",
  SERVICE: "#62a79c",
  PLUGIN: "#7197d0",
  DATA: "#a18cc9",
  CONTRACT: "#c89e61",
  POLICY: "#ba879b",
  COMPONENT: "#6f9c98",
};

const SCALE: Record<ArchitectureLevel, number> = { 0: 3.2, 1: 2.6, 2: 2, 3: 1.45 };

function colorForNode(node: ArchitectureNode): THREE.Color {
  const color = node.status === "UNKNOWN" ? KIND_COLOR[node.kind] : STATUS_COLOR[node.status];
  return new THREE.Color(color);
}

function FrameProbe({ onFrame }: { onFrame?: (sample: { deltaMs: number; elapsedMs: number }) => void }) {
  useFrame((state, delta) => {
    onFrame?.({ deltaMs: delta * 1000, elapsedMs: state.clock.elapsedTime * 1000 });
  });
  return null;
}

function DemandControls() {
  const { camera, gl, invalidate } = useThree();
  const ref = useRef<OrbitControls | null>(null);
  useEffect(() => {
    const controls = new OrbitControls(camera, gl.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.09;
    controls.minDistance = 7;
    controls.maxDistance = 60;
    controls.maxPolarAngle = Math.PI / 2.05;
    controls.target.set(0, 1.7, 0);
    const onChange = () => invalidate();
    controls.addEventListener("change", onChange);
    ref.current = controls;
    controls.update();
    invalidate();
    return () => {
      controls.removeEventListener("change", onChange);
      controls.dispose();
      ref.current = null;
    };
  }, [camera, gl, invalidate]);
  useFrame(() => ref.current?.update());
  return null;
}

function BrickInstances({
  nodes,
  selectedId,
  onSelect,
}: {
  nodes: ArchitectureNode[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  const body = useRef<THREE.InstancedMesh>(null);
  const studs = useRef<THREE.InstancedMesh>(null);
  const object = useMemo(() => new THREE.Object3D(), []);
  const selectedColor = useMemo(() => new THREE.Color("#f4d36f"), []);

  useEffect(() => {
    const mesh = body.current;
    const studMesh = studs.current;
    if (!mesh || !studMesh) return;
    nodes.forEach((node, index) => {
      const size = SCALE[node.level];
      object.position.set(node.position.x, node.position.y, node.position.z);
      object.scale.set(size, 1, size * 0.78);
      object.updateMatrix();
      mesh.setMatrixAt(index, object.matrix);
      mesh.setColorAt(index, node.id === selectedId ? selectedColor : colorForNode(node));
      for (let stud = 0; stud < 2; stud += 1) {
        object.position.set(
          node.position.x + (stud === 0 ? -size * 0.24 : size * 0.24),
          node.position.y + 0.285,
          node.position.z,
        );
        object.scale.set(size * 0.28, 1, size * 0.28);
        object.updateMatrix();
        studMesh.setMatrixAt(index * 2 + stud, object.matrix);
        studMesh.setColorAt(index * 2 + stud, node.id === selectedId ? selectedColor : colorForNode(node));
      }
    });
    mesh.instanceMatrix.needsUpdate = true;
    studMesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    if (studMesh.instanceColor) studMesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    studMesh.computeBoundingSphere();
  }, [nodes, object, selectedColor, selectedId]);

  if (!nodes.length) return null;
  return (
    <group>
      <instancedMesh
        ref={body}
        args={[undefined, undefined, nodes.length]}
        onClick={(event) => {
          event.stopPropagation();
          const node = nodes[event.instanceId ?? -1];
          if (node) onSelect(node.id);
        }}
      >
        <boxGeometry args={[1, 0.48, 0.78]} />
        <meshStandardMaterial roughness={0.82} metalness={0.02} />
      </instancedMesh>
      <instancedMesh ref={studs} args={[undefined, undefined, nodes.length * 2]} raycast={() => {}}>
        <cylinderGeometry args={[0.14, 0.14, 0.13, 8]} />
        <meshStandardMaterial roughness={0.78} metalness={0.02} />
      </instancedMesh>
    </group>
  );
}

function RelationshipLines({ nodes, edges }: { nodes: ArchitectureNode[]; edges: ArchitectureEdge[] }) {
  const geometry = useMemo(() => {
    const byId = new Map(nodes.map((node) => [node.id, node]));
    const points: THREE.Vector3[] = [];
    edges.forEach((edge) => {
      const from = byId.get(edge.from);
      const to = byId.get(edge.to);
      if (!from || !to) return;
      points.push(
        new THREE.Vector3(from.position.x, from.position.y + 0.12, from.position.z),
        new THREE.Vector3(to.position.x, to.position.y + 0.12, to.position.z),
      );
    });
    return new THREE.BufferGeometry().setFromPoints(points);
  }, [edges, nodes]);
  useEffect(() => () => geometry.dispose(), [geometry]);
  return <lineSegments geometry={geometry}><lineBasicMaterial color="#607b9b" transparent opacity={0.62} /></lineSegments>;
}

export interface ArchitectureSceneProps {
  nodes: ArchitectureNode[];
  edges: ArchitectureEdge[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onFrame?: (sample: { deltaMs: number; elapsedMs: number }) => void;
  onRendererCreated?: (renderer: THREE.WebGLRenderer) => void;
}

export default function ArchitectureScene({
  nodes,
  edges,
  selectedId,
  onSelect,
  onFrame,
  onRendererCreated,
}: ArchitectureSceneProps) {
  const [webglAvailable, setWebglAvailable] = useState<boolean | null>(null);

  useEffect(() => {
    try {
      const probeCanvas = document.createElement("canvas");
      const context = (probeCanvas.getContext("webgl2") || probeCanvas.getContext("webgl")) as
        | WebGLRenderingContext
        | WebGL2RenderingContext
        | null;
      setWebglAvailable(!!context);
      context?.getExtension("WEBGL_lose_context")?.loseContext();
    } catch {
      setWebglAvailable(false);
    }
  }, []);

  const layers = useMemo(
    () => ([0, 1, 2, 3] as ArchitectureLevel[]).map((level) => ({
      level,
      nodes: nodes.filter((node) => node.level === level),
    })),
    [nodes],
  );
  if (webglAvailable === false) {
    return <div className="arch-canvas-fallback" role="status">WebGL tidak tersedia. Object stack dan inspector 2D tetap dapat digunakan.</div>;
  }

  if (webglAvailable === null) {
    return <div className="arch-loading" role="status">Memeriksa dukungan WebGL…</div>;
  }

  return (
    <Canvas
      camera={{ position: [22, 20, 26], fov: 42, near: 0.1, far: 160 }}
      dpr={[1, 1.5]}
      frameloop="demand"
      gl={{ antialias: false, alpha: true, powerPreference: "low-power" }}
      fallback={<div className="arch-canvas-fallback">WebGL tidak tersedia. Object stack dan inspector 2D tetap dapat digunakan.</div>}
      onPointerMissed={() => onSelect("")}
      onCreated={(state) => onRendererCreated?.(state.gl)}
    >
      <color attach="background" args={["#09121f"]} />
      <ambientLight intensity={1.4} />
      <directionalLight position={[8, 16, 10]} intensity={1.25} />
      <gridHelper args={[100, 100, "#314761", "#1a2a40"]} position={[0, 0.02, 0]} />
      <axesHelper args={[2]} />
      <RelationshipLines nodes={nodes} edges={edges} />
      {layers.map((layer) => (
        <BrickInstances key={layer.level} nodes={layer.nodes} selectedId={selectedId} onSelect={onSelect} />
      ))}
      <DemandControls />
      {onFrame && <FrameProbe onFrame={onFrame} />}
    </Canvas>
  );
}
