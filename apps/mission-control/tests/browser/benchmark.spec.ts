import { expect, test } from "@playwright/test";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";

type BrowserReport = {
  workload: { nodes: number; edges: number; levels: Record<string, number>; sourceBackedNodes: number; sourceBackedEdges: number; syntheticExtensionNodes: number; syntheticExtensionEdges: number };
  graphics: {
    webgl: boolean;
    renderer: string | null;
    drawCalls: number | null;
    geometries: number | null;
    textures: number | null;
    frameIntervalMs: { count: number; p50: number | null; p95: number | null; max: number | null };
    renderSubmitMs: { count: number; p50: number | null; p95: number | null; max: number | null };
    firstFrameMs: number | null;
  };
  device: {
    userAgent: string;
    hardwareConcurrency: number;
    deviceMemoryGb: number | null;
    viewport: { width: number; height: number; devicePixelRatio: number };
  };
  method: Record<string, string>;
};

async function exerciseScene(page: import("@playwright/test").Page): Promise<BrowserReport & { jsTransferBytes: number }> {
  await page.goto("/?mode=benchmark");
  await expect(page.getByRole("heading", { name: /500-node benchmark/ })).toBeVisible();
  const canvas = page.locator("canvas");
  await expect(canvas).toBeVisible();
  const webgl = await canvas.evaluate((element) => {
    const target = element as HTMLCanvasElement;
    return !!(target.getContext("webgl2") || target.getContext("webgl"));
  });
  expect(webgl).toBe(true);

  const bounds = await canvas.boundingBox();
  expect(bounds).not.toBeNull();
  const x = bounds!.x + bounds!.width / 2;
  const y = bounds!.y + bounds!.height / 2;
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + 160, y + 55, { steps: 28 });
  await page.mouse.move(x + 250, y - 35, { steps: 20 });
  await page.mouse.up();
  await page.waitForTimeout(1400);

  await expect.poll(async () => page.evaluate(() => {
    return window.__HSO_BENCHMARK__?.report().graphics.frameIntervalMs.count ?? 0;
  })).toBeGreaterThan(10);

  const report = await page.evaluate(() => window.__HSO_BENCHMARK__!.report());
  const jsTransferBytes = await page.evaluate(() => {
    return performance.getEntriesByType("resource")
      .filter((entry) => entry.name.endsWith(".js"))
      .reduce((total, entry) => {
        const resource = entry as PerformanceResourceTiming;
        return total + (resource.transferSize || resource.encodedBodySize || 0);
      }, 0);
  });

  return { ...report, jsTransferBytes };
}

function distribution(values: number[]) {
  const sorted = [...values].sort((a, b) => a - b);
  const p = (percentile: number) => {
    if (!sorted.length) return null;
    const index = Math.min(sorted.length - 1, Math.ceil((percentile / 100) * sorted.length) - 1);
    return Number(sorted[index].toFixed(3));
  };
  return {
    count: sorted.length,
    p50: p(50),
    p95: p(95),
    max: sorted.length ? Number(sorted[sorted.length - 1].toFixed(3)) : null,
  };
}

test("500-node / 850-edge render benchmark: runner baseline and low-end emulation", async ({ page }, testInfo) => {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("Network.enable");
  await cdp.send("Network.setCacheDisabled", { cacheDisabled: true });

  // Profile A: runner baseline. Chromium uses SwiftShader in this controlled CI setup.
  await page.setViewportSize({ width: 1440, height: 960 });
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: 1 });
  const baseline = await exerciseScene(page);

  // Profile B: explicit low-end approximation, not a physical device measurement.
  await page.setViewportSize({ width: 390, height: 844 });
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: 4 });
  const lowEnd = await exerciseScene(page);

  // Measure object-stack click -> inspector DOM update on the same 500-node graph.
  await page.goto("/?mode=workspace-500");
  await expect(page.getByRole("heading", { name: "Lightweight 3D Rendering Core" })).toBeVisible();
  await page.getByRole("button", { name: "L3" }).click();
  await expect(page.getByText("500/500 objek")).toBeVisible();

  const selectionSamples = await page.evaluate(async (labels: string[]) => {
    const results: number[] = [];
    const inspector = document.querySelector(".arch-inspector-title h3");
    if (!inspector) throw new Error("Inspector heading not found.");

    for (const label of labels) {
      const button = [...document.querySelectorAll<HTMLButtonElement>(".arch-object-row")]
        .find((candidate) => candidate.textContent?.includes(label));
      if (!button) throw new Error("Object row missing: " + label);

      const started = performance.now();
      await new Promise<void>((resolve, reject) => {
        const observer = new MutationObserver(() => {
          if (inspector.textContent?.trim() === label) {
            observer.disconnect();
            window.clearTimeout(timeout);
            resolve();
          }
        });
        observer.observe(inspector, { childList: true, characterData: true, subtree: true });
        const timeout = window.setTimeout(() => {
          observer.disconnect();
          reject(new Error("Inspector update timeout for " + label));
        }, 2000);
        button.click();
        if (inspector.textContent?.trim() === label) {
          observer.disconnect();
          window.clearTimeout(timeout);
          resolve();
        }
      });
      results.push(performance.now() - started);
    }
    return results;
  }, ["Object 001", "Object 041", "Object 081", "Object 121", "Object 161", "Object 201", "Object 241", "Object 281", "Object 301", "Contract 001"]);

  const output = {
    schemaVersion: "1.0.0",
    capturedAt: new Date().toISOString(),
    evidenceClass: "CI_BROWSER_MEASUREMENT",
    host: "GitHub-hosted Linux runner; Chromium; SwiftShader software renderer",
    workload: {
      nodes: baseline.workload.nodes,
      edges: baseline.workload.edges,
      sourceBackedNodes: baseline.workload.sourceBackedNodes,
      sourceBackedEdges: baseline.workload.sourceBackedEdges,
      syntheticExtensionNodes: baseline.workload.syntheticExtensionNodes,
      syntheticExtensionEdges: baseline.workload.syntheticExtensionEdges,
      distribution: baseline.workload.levels,
    },
    baseline,
    lowEndEmulation: {
      ...lowEnd,
      profile: {
        cpuThrottleRate: 4,
        viewport: "390x844",
        deviceScaleFactor: 1,
        rendering: "SwiftShader software WebGL",
        physicalDevice: false,
      },
    },
    objectStackSelectionLatencyMs: distribution(selectionSamples),
    caveats: [
      "SwiftShader and CDP CPU throttling are repeatable CI approximations, not physical low-end mobile hardware.",
      "WebGLRenderer.render duration measures synchronous JavaScript submission and excludes asynchronous GPU completion.",
      "Frame intervals are R3F useFrame inter-callback intervals during scripted pointer/orbit movement; they include browser event scheduling gaps and are not sustained FPS.",
      "Memory values are Three.js renderer counters, not total browser-process or GPU memory.",
    ],
  };

  const outputPath = testInfo.outputPath("hso-360-500-node-benchmark.json");
  await mkdir(testInfo.outputDir, { recursive: true });
  await writeFile(outputPath, JSON.stringify(output, null, 2) + "\n", "utf8");
  await testInfo.attach("hso-360-500-node-benchmark", { path: outputPath, contentType: "application/json" });

  const sourceGraph = JSON.parse(
    await readFile(resolve(process.cwd(), "src/lib/architecture/source-graph.json"), "utf8"),
  ) as { nodes: unknown[]; edges: unknown[] };

  expect(baseline.workload.nodes).toBe(500);
  expect(baseline.workload.edges).toBe(850);
  expect(baseline.workload.sourceBackedNodes).toBe(sourceGraph.nodes.length);
  expect(baseline.workload.sourceBackedEdges).toBe(sourceGraph.edges.length);
  expect(baseline.workload.syntheticExtensionNodes).toBe(500 - sourceGraph.nodes.length);
  expect(baseline.workload.syntheticExtensionEdges).toBe(850 - sourceGraph.edges.length);
  expect(baseline.graphics.webgl).toBe(true);
  expect(baseline.graphics.frameIntervalMs.count).toBeGreaterThan(10);
  expect(lowEnd.workload.nodes).toBe(500);
  expect(lowEnd.graphics.webgl).toBe(true);
  expect(lowEnd.graphics.frameIntervalMs.count).toBeGreaterThan(10);
  expect(lowEnd.graphics.drawCalls ?? 99).toBeLessThanOrEqual(16);
  expect(selectionSamples).toHaveLength(10);
});
