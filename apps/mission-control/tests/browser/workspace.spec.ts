import { expect, test } from "@playwright/test";
import { sourceGraphCounts } from "./source-graph-counts";
import { readFile } from "node:fs/promises";

test("WebGL workspace supports LOD, inspection, snap editing, local links and export", async ({ page }, testInfo) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "Lightweight 3D Rendering Core" })).toBeVisible();
  await expect(page.getByText(`${sourceGraphCounts.level2Visible}/${sourceGraphCounts.totalNodes} objek`)).toBeVisible();

  const hasWebGL = await page.locator("canvas").evaluate((canvas) => {
    const element = canvas as HTMLCanvasElement;
    return !!(element.getContext("webgl2") || element.getContext("webgl"));
  });
  expect(hasWebGL).toBe(true);

  await page.getByRole("button", { name: "L3" }).click();
  await expect(page.getByText(`${sourceGraphCounts.totalNodes}/${sourceGraphCounts.totalNodes} objek`)).toBeVisible();
  await expect(page.getByRole("button", { name: /Hyper-Orchestrator/ })).toBeVisible();

  await page.getByRole("button", { name: /SKILL ANALYZER/ }).click();
  await expect(page.locator(".arch-inspector-title h3")).toHaveText("SKILL ANALYZER");
  const position = page.locator(".arch-inspector-panel dt").filter({ hasText: "Position" }).locator("xpath=following-sibling::dd");
  const before = await position.textContent();

  await page.getByRole("button", { name: "Move east" }).click();
  const after = await position.textContent();
  expect(after).not.toBe(before);

  await page.locator(".arch-palette-item").filter({ hasText: "Plugin" }).click();
  await expect(page.locator(".arch-inspector-title h3")).toHaveText("Plugin 1");
  await expect(page.locator(".arch-inspector-title .arch-status")).toHaveText("UNKNOWN");
  await expect(page.locator(".arch-inspector-panel")).toContainText("LOCAL_DRAFT");

  await page.getByRole("button", { name: "＋ Hubungkan" }).click();
  await page.getByRole("button", { name: /INT-ANALYZER-ASFREE-001/ }).click();
  await expect(page.getByRole("status")).toContainText("Relasi lokal dibuat");

  const downloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: "Ekspor JSON" }).click();
  const download = await downloadPromise;
  const filePath = testInfo.outputPath("hso-local-draft.json");
  await download.saveAs(filePath);
  const graph = JSON.parse(await readFile(filePath, "utf8")) as { nodes: unknown[]; edges: unknown[] };
  expect(graph.nodes).toHaveLength(sourceGraphCounts.totalNodes + 1);
  expect(graph.edges).toHaveLength(sourceGraphCounts.totalEdges + 2);
  await testInfo.attach("local-draft-export", { path: filePath, contentType: "application/json" });
});
