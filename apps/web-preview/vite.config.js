import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  build: {
    rollupOptions: { input: ["index.html", "studies/index.html"] },
  },
  server: { port: 5173, strictPort: true },
});
