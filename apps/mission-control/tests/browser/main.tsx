import React from "react";
import { createRoot } from "react-dom/client";
import ArchitectureWorkspace from "@/app/architecture/architecture-workspace";
import ArchitectureBenchmark, { build500NodeWorkload } from "./benchmark";
import "@/app/architecture/architecture.css";

const mode = new URLSearchParams(window.location.search).get("mode");
const app = mode === "benchmark"
  ? <ArchitectureBenchmark />
  : mode === "workspace-500"
    ? <ArchitectureWorkspace initialGraph={build500NodeWorkload().graph} />
    : <ArchitectureWorkspace />;

createRoot(document.getElementById("root")!).render(app);
