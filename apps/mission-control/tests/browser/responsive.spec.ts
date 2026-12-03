import { expect, test } from "@playwright/test";
import { sourceGraphCounts } from "./source-graph-counts";

test("workspace remains navigable at a narrow mobile viewport", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Lightweight 3D Rendering Core" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Object stack" })).toBeVisible();

  const layout = await page.evaluate(() => ({
    viewportWidth: window.innerWidth,
    documentWidth: document.documentElement.scrollWidth,
    workbenchColumns: getComputedStyle(document.querySelector(".arch-workbench")!).gridTemplateColumns,
    sceneWidth: document.querySelector(".arch-scene-wrap")?.getBoundingClientRect().width ?? 0,
  }));
  expect(layout.documentWidth).toBeLessThanOrEqual(layout.viewportWidth + 1);
  expect(layout.sceneWidth).toBeGreaterThan(300);

  await page.getByRole("button", { name: "L3" }).click();
  await expect(page.getByText(`${sourceGraphCounts.totalNodes}/${sourceGraphCounts.totalNodes} objek`)).toBeVisible();
});
