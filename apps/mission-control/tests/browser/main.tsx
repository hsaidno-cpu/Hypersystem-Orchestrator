import React from "react";
import { createRoot } from "react-dom/client";
import ArchitectureWorkspace from "@/app/architecture/architecture-workspace";
import ArchitectureBenchmark from "./benchmark";
import "@/app/architecture/architecture.css";

const mode = new URLSearchParams(window.location.search).get("mode");
const app = mode === "benchmark" ? <ArchitectureBenchmark /> : <ArchitectureWorkspace />;

createRoot(document.getElementById("root")!).render(app);
