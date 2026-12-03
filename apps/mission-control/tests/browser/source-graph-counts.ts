import sourceGraph from "../../src/lib/architecture/source-graph.json";

const graph = sourceGraph as {
  nodes: Array<{ level: number }>;
  edges: unknown[];
};

export const sourceGraphCounts = Object.freeze({
  level2Visible: graph.nodes.filter((node) => node.level <= 2).length,
  totalNodes: graph.nodes.length,
  totalEdges: graph.edges.length,
});
