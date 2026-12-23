import type { IncomingMessage } from "node:http"

export function addresses(env: NodeJS.ProcessEnv) {
  const host = "127.0.0.1"
  function port(key: string, fallback: number) {
    const value = env[key + "_PORT"] ?? String(fallback)
    if ((env[key + "_HOST"] ?? host) !== host || !/^[1-9]\d{3,4}$/.test(value)
        || Number(value) < 1024 || Number(value) > 65535) throw Error("Invalid loopback address")
    return Number(value)
  }
  const web = port("OPENREACH_WEB", 3000)
  const api = port("OPENREACH_API", 8765)
  if (web === api) throw Error("Use distinct web and API ports")
  return { host, web, api }
}

export const proxyPath = "^/api/v1(?:/|$)"

export function guard(req: IncomingMessage, authority: string, viteEnv?: string) {
  const url = req.url ?? ""
  const { headers, headersDistinct: all } = req
  if (req.socket.remoteAddress !== "127.0.0.1" || headers.host !== authority ||
      ["host", "origin", "cookie", "authorization", "x-csrf-token", "sec-fetch-site"]
        .some(key => (all[key]?.length ?? 0) > 1) ||
      (headers.origin !== undefined && headers.origin !== "http://" + authority) ||
      ["same-site", "cross-site"].includes(headers["sec-fetch-site"] ?? "")) return 403
  const path = url.split("?")[0] ?? ""
  if (!path.startsWith("/") || /%|\\|\/\/|#|\/(?:\.|\.\.)(?:\/|$)/.test(path)) return 400
  if (/^\/api/i.test(path)) {
    if (!new RegExp(proxyPath).test(path)) return 404
    if (path !== url || !/^\/[a-zA-Z0-9_/-]+$/.test(path)) return 400
    if (req.method !== "GET" && req.method !== "HEAD" && !headers.origin) return 403
    return 0
  }
  if (req.method !== "GET" && req.method !== "HEAD") return 405
  if (path === viteEnv && path === url) return 0
  // Frontend routes, Vite's client and prebundled modules only.
  if (/^\/(?:[a-z][a-z0-9-]*|index\.html|notices\.txt|@vite\/client|@react-refresh)?$/.test(path)
      || /^\/src\/[\w/-]+\.(tsx?|css)$/.test(path)
      || /^\/node_modules\/\.vite\/deps\/[\w.-]+\.js$/.test(path)) return 0
  return 404
}
