import { fileURLToPath } from "node:url"
import { createRequire } from "node:module"
import { dirname, join } from "node:path"
import { defineConfig, normalizePath } from "vite"
import react from "@vitejs/plugin-react"
import tailwindcss from "@tailwindcss/vite"
import { addresses, guard, proxyPath } from "./boundary.ts"

const { host, web, api } = addresses(process.env)
const root = fileURLToPath(new URL(".", import.meta.url))
const viteDir = dirname(createRequire(import.meta.url).resolve("vite/package.json"))
const viteEnv = normalizePath(join(viteDir, "dist/client/env.mjs"))

export default defineConfig({
  root,
  envDir: false,
  envPrefix: [],
  plugins: [{
    name: "openreach-loopback",
    enforce: "pre",
    config(_, env) {
      if (env.isPreview) throw Error("Serve the build through FastAPI")
    },
    configResolved(config) {
      if (config.command === "serve" && (config.server.host !== host
          || config.server.port !== web || !config.server.strictPort || config.server.cors
          || config.server.ws !== false)) {
        throw Error("Use the configured loopback dev server or serve the build through FastAPI")
      }
    },
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const status = guard(req, host + ":" + web, "/@fs/" + viteEnv)
        res.setHeader("X-Frame-Options", "DENY")
        res.setHeader("Referrer-Policy", "no-referrer")
        if (!status) return next()
        res.writeHead(status).end()
      })
      server.httpServer?.on("upgrade", (_, socket) => socket.destroy())
    },
  }, react(), tailwindcss()],
  server: {
    host, port: web, strictPort: true, cors: false, hmr: false, ws: false,
    fs: { strict: true, allow: [root, viteEnv] },
    proxy: {
      [proxyPath]: { target: "http://" + host + ":" + api, changeOrigin: true, ws: false },
    },
  },
  build: { sourcemap: false },
})
