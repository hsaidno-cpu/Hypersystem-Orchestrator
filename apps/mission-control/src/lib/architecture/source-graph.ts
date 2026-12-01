import graphJson from "./source-graph.json";
import { validateArchitectureGraph } from "./model";
import type { ArchitectureGraph } from "./model";

export const sourceArchitectureGraph = graphJson as unknown as ArchitectureGraph;

const validationErrors = validateArchitectureGraph(sourceArchitectureGraph);
if (validationErrors.length > 0) {
  throw new Error("Invalid source-backed HSO architecture graph: " + validationErrors.join(" "));
}
