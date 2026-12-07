import { architectureExample, validateArchitectureGraph } from "./model";

const errors = validateArchitectureGraph(architectureExample);
if (errors.length > 0) {
  throw new Error(`Invalid HSO 360 example graph: ${errors.join(" ")}`);
}

export const demoArchitectureGraph = architectureExample;
