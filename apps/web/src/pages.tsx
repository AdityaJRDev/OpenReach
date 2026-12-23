import { useState } from "react"
import {
  Activity, ArrowRight, ArrowUpRight, BookOpenText, Building2, Check, ChevronRight,
  Clipboard, Database, FileChartColumn, KeyRound, Lightbulb, Link2Off, LockKeyhole,
  MessagesSquare, Monitor, Moon, Radar, RefreshCw, Server, ShieldCheck, Sun,
  Terminal, UsersRound, Workflow, type LucideIcon,
} from "lucide-react"
import { Brand, Signal } from "./Brand"
import { Input, Skeleton } from "./ui"
import type { Health } from "./api"
import type { useSession } from "./session"

export const modules: { path: string; name: string; icon: LucideIcon; detail: string }[] = [
  {path:"/problem-radar", name:"Problem Radar", icon:Radar, detail:"Find recurring problems in permitted research material."},
  {path:"/idea-validator", name:"Idea Validator", icon:Lightbulb, detail:"Weigh an idea against supporting and conflicting evidence."},
  {path:"/competitor-intelligence", name:"Competitor Intelligence", icon:Building2, detail:"Compare alternatives and track gaps customers mention."},
  {path:"/customer-discovery", name:"Customer Discovery", icon:UsersRound, detail:"Identify potential audiences from authorized sources."},
  {path:"/ai-reply-studio", name:"AI Reply Studio", icon:MessagesSquare, detail:"Draft replies for human review using verified facts."},
  {path:"/research-reports", name:"Research Reports", icon:FileChartColumn, detail:"Bring findings and their sources into a research report."},
  {path:"/automation-center", name:"Automation Center", icon:Workflow, detail:"Schedule approved research and monitor local jobs."},
  {path:"/opportunity-crm", name:"Opportunity CRM", icon:BookOpenText, detail:"Keep opportunities, notes and follow-ups together."},
]
const themes = { system: Monitor, light: Sun, dark: Moon }
export type Theme = keyof typeof themes
export type Appearance = {theme: Theme; setTheme: (value: Theme) => void}
export function ThemePicker({theme, setTheme}: Appearance) {
  return <div className="themes" role="group" aria-label="Appearance">
    {(Object.keys(themes) as Theme[]).map(key => {
      const Icon = themes[key]
      return <button key={key} title={key + " theme"} aria-label={key + " theme"} aria-pressed={theme === key}
        onClick={() => setTheme(key)}><Icon size={16}/></button>
    })}
  </div>
}

const command = "..\\..\\.venv\\Scripts\\python.exe -B -m app pair"
function Instructions() {
  const [copied, setCopied] = useState("")
  async function copy() {
    try { await navigator.clipboard.writeText(command); setCopied("Command copied") }
    catch { setCopied("Select the command to copy it manually.") }
  }
  return <aside className="instructions">
    <h2><Terminal size={17}/> Get a pairing code</h2>
    <p>In a second PowerShell window, run this from <strong>apps/api</strong>.</p>
    <div className="flex items-center gap-1 mt-2">
      <code>{command}</code>
      <button className="icon" aria-label="Copy command" onClick={copy}>
        {copied === "Command copied" ? <Check size={16}/> : <Clipboard size={16}/>}
      </button>
    </div>
    <small role="status">{copied}</small>
  </aside>
}

export function Pairing({session:s, appearance}: {session: ReturnType<typeof useSession>; appearance: Appearance}) {
  return <main className="pairing">
    <div className="art">
      <Brand/><Signal/>
      <div><h2>Market intelligence,<br/>on your machine.</h2>
        <p>Your research stays local. No cloud account required.</p></div>
    </div>
    <div className="pair-body">
      <div className="pair-top flex items-center justify-between"><Brand/><ThemePicker {...appearance}/></div>
      <section className="pair-form">
        {s.phase === "loading" ? <div role="status">Checking local session…
          <Skeleton className="mt-6 h-12"/><Skeleton className="mt-3 h-12"/></div>
        : s.phase === "error" ? <>
          <span className="tile"><Link2Off/></span><h1>Connection interrupted</h1>
          <p role="alert">{s.message} Make sure OpenReach is running.</p>
          <button className="primary" disabled={s.busy} onClick={()=>s.run()}><RefreshCw size={17}/> Retry connection</button>
          {s.wasPaired && <button className="secondary mt-3" disabled={s.busy} onClick={()=>s.run("logout")}>Retry sign out</button>}
        </> : <>
          <span className="tile"><KeyRound/></span>
          <h1>Pair this browser</h1>
          <p>Enter your one-time code to open the local workspace. The code expires in five minutes.</p>
          <form autoComplete="off" onSubmit={e => {
            // The browser sends the code only through the API client.
            e.preventDefault()
            const input = e.currentTarget.querySelector("input")!
            const code = input.value.trim()
            input.value = ""
            void s.run("pair",code)
          }}>
            <label htmlFor="code">Pairing code</label>
            <Input id="code" type="password" placeholder="Paste your pairing code" required maxLength={64}
              autoComplete="off" spellCheck={false} disabled={s.busy} aria-describedby="feedback"/>
            <div role="status" id="feedback">{s.message}</div>
            <button className="primary w-full" disabled={s.busy}>{s.busy ? "Connecting…" : "Open workspace"}<ArrowRight size={18}/></button>
          </form>
          <Instructions/>
        </>}
      </section>
      <footer className="flex items-center justify-center gap-2">
        <LockKeyhole size={14}/>{s.health ? "Connected to local server" : "Local access only"}</footer>
    </div>
  </main>
}

export function Status({health}: {health: Health}) {
  return <div className="status-grid">
    <article><Server/><div>Local API<strong>Connected</strong></div></article>
    <article><Database/><div>SQLite database<strong>{health.db === "ok" && "Healthy"}</strong></div></article>
    <article><ShieldCheck/><div>Browser session<strong>Paired</strong></div></article>
  </div>
}

export function Dashboard({health}: {health: Health}) {
  return <>
    <section className="hero">
      <Signal/>
      <div className="relative">
        <span className="eyebrow"><LockKeyhole size={13}/> Local workspace</span>
        <h1>Welcome to OpenReach</h1>
        <p>Your browser is paired. Research tools are in development.</p>
        <a href="/system">View system details <ArrowRight size={16}/></a>
      </div>
    </section>
    <Status health={health}/>
    <h2 className="section-title">Research tools</h2>
    <div className="module-grid">
      {modules.map(({path,name,icon:Icon}) => <a key={path} href={path}>
        <span className="tile"><Icon size={20}/></span>{name}
        <span className="tag">Planned</span><ChevronRight size={16}/>
      </a>)}
    </div>
  </>
}

export function Details({path,health,appearance}: {path:string; health:Health; appearance:Appearance}) {
  const module = modules.find(item=>item.path===path)
  if (path === "/settings") return <>
    <h1>Settings</h1>
    <div className="panel setting"><div><h2>Appearance</h2><p>Theme for this browser · {appearance.theme}</p></div>
      <ThemePicker {...appearance}/></div>
    <a className="panel setting" href="/system">System information <ArrowRight size={17}/></a>
  </>
  if (path === "/system") return <>
    <h1>System information</h1><Status health={health}/>
    <dl className="panel">
      <div><dt>API version</dt><dd>{health.version}</dd></div>
      <div><dt>Browser origin</dt><dd>{location.origin}</dd></div>
      <div><dt>Storage</dt><dd>Local SQLite</dd></div>
      <div><dt>External integrations</dt><dd>Unavailable</dd></div>
      <div><dt>Local AI</dt><dd>Planned for M4</dd></div>
    </dl>
    <a className="text-link" href="/notices.txt">Open source notices <ArrowUpRight size={16}/></a>
  </>
  const Icon = module?.icon ?? Activity
  return <section className="empty panel">
    <span className="tile"><Icon/></span>
    <h1>{module?.name ?? "Page not found"}</h1><p>{module?.detail}</p>
    {module && <p>This tool is planned. No research has been run.</p>}
    <a className="secondary" href="/">Back to dashboard</a>
  </section>
}
