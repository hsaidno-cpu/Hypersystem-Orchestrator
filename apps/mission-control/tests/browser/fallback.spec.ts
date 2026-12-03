import { expect, test } from "@playwright/test";
import { sourceGraphCounts } from "./source-graph-counts";

test("2D object stack and inspector remain usable when WebGL is unavailable", async ({ page }) => {
  await page.goto("/");

  const webglContext = await page.evaluate(() => {
    const canvas = document.createElement("canvas");
    return !!(canvas.getContext("webgl2") || canvas.getContext("webgl"));
  });
  expect(webglContext).toBe(false);

  await expect(page.getByText("WebGL tidak tersedia. Object stack dan inspector 2D tetap dapat digunakan.")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Object stack" })).toBeVisible();
  await expect(page.getByText(`${sourceGraphCounts.level2Visible}/${sourceGraphCounts.totalNodes} objek`)).toBeVisible();

  await page.getByRole("button", { name: /SKILL ANALYZER/ }).click();
  await expect(page.locator(".arch-inspector-title h3")).toHaveText("SKILL ANALYZER");
});
