import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

const workspaceRoot = fileURLToPath(new URL(".", import.meta.url));
const outputDirectory = fileURLToPath(new URL("../../public/iewo", import.meta.url));
const inputHtml = fileURLToPath(new URL("./mcp-app.html", import.meta.url));

export default defineConfig({
  root: workspaceRoot,
  plugins: [viteSingleFile()],
  build: {
    target: "es2022",
    minify: true,
    cssMinify: true,
    sourcemap: false,
    rollupOptions: {
      input: inputHtml,
    },
    outDir: outputDirectory,
    emptyOutDir: false,
  },
});
