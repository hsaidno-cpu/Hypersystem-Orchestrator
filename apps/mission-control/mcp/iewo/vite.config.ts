import { defineConfig } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

export default defineConfig({
  plugins: [viteSingleFile()],
  build: {
    target: "es2022",
    minify: true,
    cssMinify: true,
    sourcemap: false,
    rollupOptions: {
      input: "mcp/iewo/mcp-app.html",
    },
    outDir: "public/iewo",
    emptyOutDir: false,
  },
});
