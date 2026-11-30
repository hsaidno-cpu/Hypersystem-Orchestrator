import exampleGraph from "./example-graph.json";

export const ARCHITECTURE_LEVELS = [0, 1, 2, 3] as const;
export type ArchitectureLevel = (typeof ARCHITECTURE_LEVELS)[number];

export type ArchitectureStatus =
  | "VERIFIED"
  | "IN_PROGRESS"
  | "DEGRADED"
  | "BLOCKED"
  | "UNKNOWN";

export type ArchitectureNodeKind =
  | "PLATFORM"
  | "DOMAIN"
  | "REPOSITORY"
  | "SERVICE"
  | "PLUGIN"
  | "DATA"
  | "CONTRACT"
  | "POLICY"
  | "COMPONENT";

export type ArchitectureEdgeKind =
  | "CONTAINS"
  | "DEPENDS_ON"
  | "USES"
  | "ROUTES_TO"
  | "RELATED_TO";

export type ArchitectureSourceState =
  | "REFERENCE_ONLY"
  | "NOT_LINKED"
  | "LOCAL_DRAFT"
  | "VERIFIED_SOURCE";

export interface ArchitecturePosition {
  x: number;
  y: number;
  z: number;
}

export type ArchitectureAttribute = string | number | boolean | null;

export interface ArchitectureNode {
  id: string;
  label: string;
  kind: ArchitectureNodeKind;
  level: ArchitectureLevel;
  parent_id: string | null;
  position: ArchitecturePosition;
  status: ArchitectureStatus;
  summary: string;
  source: {
    state: ArchitectureSourceState;
    ref: string | null;
  };
  evidence_ref: string | null;
  attributes?: Record<string, ArchitectureAttribute>;
}

export interface ArchitectureEdge {
  id: string;
  from: string;
  to: string;
  kind: ArchitectureEdgeKind;
  evidence_status: "VERIFIED" | "UNKNOWN";
  evidence_ref: string | null;
}

export interface ArchitectureGraph {
  schema_version: "1.0.0";
  graph_id: string;
  snapshot: {
    mode: "DEMO_FIXTURE" | "SOURCE_SNAPSHOT" | "LIVE_READ_MODEL";
    authoritative: boolean;
    captured_at: string | null;
    source_commit: string | null;
    note: string;
  };
  nodes: ArchitectureNode[];
  edges: ArchitectureEdge[];
}

export const GRID_SIZE = 2;

export function snapCoordinate(value: number, gridSize = GRID_SIZE): number {
  if (!Number.isFinite(value) || !Number.isFinite(gridSize) || gridSize <= 0) {
    throw new Error("Coordinate and grid size must be finite; grid size must be positive.");
  }
  return Math.round(value / gridSize) * gridSize;
}

export function getVisibleGraph(graph: ArchitectureGraph, maxLevel: ArchitectureLevel) {
  const nodes = graph.nodes.filter((node) => node.level <= maxLevel);
  const visibleIds = new Set(nodes.map((node) => node.id));
  const edges = graph.edges.filter(
    (edge) => visibleIds.has(edge.from) && visibleIds.has(edge.to),
  );
  return { nodes, edges };
}

export function validateArchitectureGraph(graph: ArchitectureGraph): string[] {
  const errors: string[] = [];
  const nodeIds = new Set<string>();
  const edgeIds = new Set<string>();
  const nodeById = new Map<string, ArchitectureNode>();

  if (graph.snapshot.mode === "DEMO_FIXTURE" && graph.snapshot.authoritative) {
    errors.push("DEMO_FIXTURE must never be marked authoritative.");
  }

  for (const node of graph.nodes) {
    if (nodeIds.has(node.id)) errors.push("Duplicate node id: " + node.id);
    nodeIds.add(node.id);
    nodeById.set(node.id, node);
    if (node.status === "VERIFIED" && !node.evidence_ref) {
      errors.push("VERIFIED node " + node.id + " requires evidence_ref.");
    }
    if (graph.snapshot.mode === "SOURCE_SNAPSHOT" && node.status !== "UNKNOWN") {
      errors.push("SOURCE_SNAPSHOT node " + node.id + " must remain UNKNOWN.");
    }
    if (![node.position.x, node.position.y, node.position.z].every(Number.isFinite)) {
      errors.push("Node " + node.id + " has a non-finite position.");
    }
  }

  for (const node of graph.nodes) {
    if (!node.parent_id) continue;
    const parent = nodeById.get(node.parent_id);
    if (!parent) {
      errors.push("Node " + node.id + " references missing parent " + node.parent_id + ".");
      continue;
    }
    if (parent.level >= node.level) {
      errors.push("Parent " + parent.id + " must be at a shallower level than " + node.id + ".");
    }
  }

  for (const edge of graph.edges) {
    if (edgeIds.has(edge.id)) errors.push("Duplicate edge id: " + edge.id);
    edgeIds.add(edge.id);
    if (!nodeById.has(edge.from)) errors.push("Edge " + edge.id + " has missing source " + edge.from + ".");
    if (!nodeById.has(edge.to)) errors.push("Edge " + edge.id + " has missing target " + edge.to + ".");
    if (edge.from === edge.to) errors.push("Edge " + edge.id + " cannot point to itself.");
    if (edge.evidence_status === "VERIFIED" && !edge.evidence_ref) {
      errors.push("VERIFIED edge " + edge.id + " requires evidence_ref.");
    }
  }

  return errors;
}

export const architectureExample = (exampleGraph as unknown) as ArchitectureGraph;
