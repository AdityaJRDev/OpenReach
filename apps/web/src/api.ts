export type Health = { version: string; db: "ok" }

export class ApiError extends Error {
  readonly status: number
  constructor(status: number) {
    super("Local request failed")
    this.status = status
  }
}

export const validToken = (v: unknown): v is string =>
  typeof v === "string" && /^[A-Za-z0-9_-]{43}$/.test(v)

async function request(path: "health" | "session", method = "GET", headers?: HeadersInit) {
  try {
    const response = await fetch("/api/v1/" + path, {
      method, headers, credentials: "same-origin", mode: "same-origin", redirect: "error",
      cache: "no-store", signal: AbortSignal.timeout(6000),
    })
    if (!response.ok) throw new ApiError(response.status)
    if (method === "DELETE" && response.status === 204) return
    if (response.status !== (method === "POST" ? 201 : 200)) throw new ApiError(502)
    return await response.json() as unknown
  } catch (err) {
    throw err instanceof ApiError ? err : new ApiError(0)
  }
}

function session(data: unknown) {
  if (data && typeof data === "object" && "csrf_token" in data && validToken(data.csrf_token)) {
    return data.csrf_token
  }
  throw new ApiError(502)
}

export const api = {
  async health(): Promise<Health> {
    const data = await request("health")
    if (!data || typeof data !== "object" || !("version" in data) || !("db" in data)
        || data.db !== "ok" || typeof data.version !== "string"
        || !/^\d+\.\d+\.\d+$/.test(data.version)) throw new ApiError(502)
    return { version: data.version, db: data.db }
  },
  async current() { return session(await request("session")) },
  async pair(code: string) {
    if (!validToken(code)) throw new ApiError(401)
    return session(await request("session", "POST", { Authorization: "Bearer " + code }))
  },
  async logout(csrf: string) {
    if (!validToken(csrf)) throw new ApiError(403)
    await request("session", "DELETE", { "X-CSRF-Token": csrf })
  },
}
