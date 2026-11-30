import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import { defineConfig } from "vite";

const appRoot = dirname(fileURLToPath(import.meta.url));

export default defineConfig({
  root: resolve(appRoot, "tests/browser"),
  esbuild: { tsconfigRaw: { compilerOptions: { jsx: "react-jsx" } } },
  resolve: {
    alias: {
      "@": resolve(appRoot, "src"),
      "next/dynamic": resolve(appRoot, "tests/browser/next-dynamic.tsx"),
      "next/link": resolve(appRoot, "tests/browser/next-link.tsx"),
    },
  },
  build: {
    outDir: resolve(appRoot, ".browser-test-dist"),
    emptyOutDir: true,
    sourcemap: true,
  },
  server: {
    host: "127.0.0.1",
    port: 4173,
    strictPort: true,
  },
  preview: {
    host: "127.0.0.1",
    port: 4173,
    strictPort: true,
  },
});
