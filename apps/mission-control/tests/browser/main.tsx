import React from "react";
import { createRoot } from "react-dom/client";
import ArchitectureWorkspace from "@/app/architecture/architecture-workspace";
import ArchitectureBenchmark, { build500NodeWorkload } from "./benchmark";
import "@/app/architecture/architecture.css";

const mode = new URLSearchParams(window.location.search).get("mode");
const benchmarkGraph = build500NodeWorkload().graph;
const app = mode === "benchmark"
  ? <ArchitectureBenchmark />
  : mode === "workspace-500"
    ? <ArchitectureWorkspace initialGraph={benchmarkGraph} />
    : <ArchitectureWorkspace />;

createRoot(document.getElementById("root")!).render(app);
