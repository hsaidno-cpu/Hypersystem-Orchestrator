import { expect, test } from "@playwright/test";

test("workspace remains navigable at a narrow mobile viewport", async ({ page }) => {
  await page.goto("/tests/browser/index.html");
  await expect(page.getByRole("heading", { name: "Lightweight 3D Rendering Core" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Object stack" })).toBeVisible();

  const layout = await page.evaluate(() => ({
    viewportWidth: window.innerWidth,
    documentWidth: document.documentElement.scrollWidth,
    workbenchColumns: getComputedStyle(document.querySelector(".arch-workbench")!).gridTemplateColumns,
    canvasWidth: document.querySelector("canvas")?.getBoundingClientRect().width ?? 0,
  }));
  expect(layout.documentWidth).toBeLessThanOrEqual(layout.viewportWidth + 1);
  expect(layout.canvasWidth).toBeGreaterThan(300);

  await page.getByRole("button", { name: "L3" }).click();
  await expect(page.getByText("69/69 objek")).toBeVisible();
});
