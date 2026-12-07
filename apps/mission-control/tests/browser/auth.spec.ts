import { expect, test } from "@playwright/test";

test("server route rejects a visitor without a Supabase session", async ({ page }) => {
  await page.goto("http://127.0.0.1:3100/architecture");
  await expect(page).toHaveURL(/\/login(?:\?|$)/);
});
