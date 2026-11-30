import { defineConfig } from "@playwright/test";

const onCi = !!process.env.CI;

export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "**/*.spec.ts",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 45_000,
  expect: { timeout: 8_000 },
  outputDir: "test-results",
  reporter: [
    ["list"],
    ["html", { outputFolder: "playwright-report", open: "never" }],
  ],
  use: {
    baseURL: "http://127.0.0.1:4173",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "retain-on-failure",
  },
  projects: [
    {
      name: "webgl-desktop",
      testMatch: /workspace\.spec\.ts/,
      use: {
        viewport: { width: 1440, height: 960 },
        launchOptions: {
          args: ["--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"],
        },
      },
    },
    {
      name: "webgl-disabled",
      testMatch: /fallback\.spec\.ts/,
      use: {
        viewport: { width: 1280, height: 900 },
        launchOptions: {
          args: ["--disable-webgl", "--disable-3d-apis", "--disable-gpu"],
        },
      },
    },
    {
      name: "low-end-emulated",
      testMatch: /benchmark\.spec\.ts/,
      use: {
        viewport: { width: 390, height: 844 },
        launchOptions: {
          args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"],
        },
      },
    },
    {
      name: "mobile-responsive",
      testMatch: /responsive\.spec\.ts/,
      use: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 },
    },
    {
      name: "server-auth-guard",
      testMatch: /auth\.spec\.ts/,
    },
  ],
  webServer: [
    {
      command: "node tests/browser/mock-supabase.mjs",
      url: "http://127.0.0.1:3999/health",
      reuseExistingServer: !onCi,
      timeout: 30_000,
    },
    {
      command: "npm run start -- --hostname 127.0.0.1 --port 3100",
      url: "http://127.0.0.1:3100/",
      reuseExistingServer: !onCi,
      timeout: 120_000,
      env: {
        NEXT_PUBLIC_SUPABASE_URL: "http://127.0.0.1:3999",
        NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY: "sb_publishable_e2e_mock_key",
      },
    },
    {
      command: "npm run browser:preview",
      url: "http://127.0.0.1:4173/tests/browser/index.html",
      reuseExistingServer: !onCi,
      timeout: 60_000,
    },
  ],
});
