import { useCallback, useEffect, useRef, useState } from "react"
import { api, ApiError, type Health } from "./api.ts"

type Phase = "loading" | "pair" | "active" | "error"
type Action = "check" | "logout" | "pair"

export function useSession() {
  const [phase, setPhase] = useState<Phase>("loading")
  const [health, setHealth] = useState<Health>()
  const [message, setMessage] = useState("")
  const [busy, setBusy] = useState(false)
  const csrf = useRef("")
  const pending = useRef(false)

  const run = useCallback(async (action: Action = "check", code = "") => {
    if (pending.current) return
    pending.current = true
    setBusy(true)
    try {
      if (action === "logout") {
        await api.logout(csrf.current)
        csrf.current = ""
        setPhase("pair")
        setMessage("Signed out of this browser.")
        return
      }
      setHealth(await api.health())
      if (action === "pair") await api.pair(code)
      // Confirm the browser actually accepted its HttpOnly cookie.
      csrf.current = await api.current()
      setPhase("active")
      setMessage("")
    } catch (error) {
      const status = error instanceof ApiError ? error.status : 0
      if (status === 401) {
        setPhase("pair")
        if (action === "pair") setMessage("Pairing failed. Allow local cookies and try a fresh code.")
        else if (csrf.current) setMessage("Session ended. Pair this browser again.")
        csrf.current = ""
      } else {
        setHealth(undefined)
        setPhase("error")
        const problem = status === 403 ? "Access denied. Check the local address and mode."
          : status === 503 ? "SQLite is unavailable. Check the backend."
          : status ? "Unexpected response from the local server." : "Cannot reach the local server."
        setMessage((action === "logout" ? "Sign-out unconfirmed. " : "") + problem)
      }
    } finally {
      setBusy(false)
      pending.current = false
    }
  }, [])

  useEffect(() => { void run() }, [run])
  useEffect(() => {
    if (phase !== "active") return
    const refresh = () => { if (!document.hidden) void run() }
    const timer = window.setInterval(refresh, 30000)
    window.addEventListener("focus", refresh)
    document.addEventListener("visibilitychange", refresh)
    window.addEventListener("pageshow", refresh)
    return () => {
      clearInterval(timer)
      window.removeEventListener("focus", refresh)
      document.removeEventListener("visibilitychange", refresh)
      window.removeEventListener("pageshow", refresh)
    }
  }, [phase, run])
  return { phase, health, message, busy, run, wasPaired: Boolean(csrf.current) }
}
