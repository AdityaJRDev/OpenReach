import { useEffect, useRef, useState, type MouseEvent } from "react"
import { createRoot } from "react-dom/client"
import { Activity, LayoutDashboard, LogOut, Menu, Settings, X } from "lucide-react"
import { Brand } from "./Brand"
import { Dashboard, Details, modules, Pairing, ThemePicker, type Theme } from "./pages"
import { useSession } from "./session"
import "./styles.css"

function initialTheme(): Theme {
  try {
    const theme = localStorage.getItem("openreach.theme")
    if (theme === "dark" || theme === "light") return theme
  } catch { /* Storage can be disabled by the browser. */ }
  return "system"
}

const overview = {path:"/", name:"Dashboard", icon:LayoutDashboard}
const tools = [
  {path:"/system", name:"System information", icon:Activity},
  {path:"/settings", name:"Settings", icon:Settings},
]
const links = [overview, ...modules, ...tools]

function App() {
  const session = useSession()
  const [theme, setTheme] = useState(initialTheme)
  const [path, setPath] = useState(location.pathname)
  const drawer = useRef<HTMLDialogElement>(null)
  const content = useRef<HTMLElement>(null)
  const title = links.find(link=>link.path === path)?.name ?? "Page not found"
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try { localStorage.setItem("openreach.theme", theme) } catch { /* session only */ }
  }, [theme])
  useEffect(() => {
    function pop() { setPath(location.pathname); drawer.current?.close() }
    window.addEventListener("popstate", pop)
    return () => window.removeEventListener("popstate", pop)
  }, [])
  useEffect(() => {
    document.title = (session.phase === "active" ? title : "Local access") + " · OpenReach"
    content.current?.focus()
    window.scrollTo(0, 0)
  }, [path, session.phase, title])

  function route(event: MouseEvent) {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    const link = (event.target as Element).closest("a")
    if (!link || link.origin !== location.origin || link.hash || !links.some(item=>item.path===link.pathname)) return
    event.preventDefault()
    drawer.current?.close()
    if (path !== link.pathname) history.pushState(null, "", link.pathname)
    setPath(link.pathname)
  }

  const appearance = {theme, setTheme}
  if (session.phase !== "active" || !session.health) return <Pairing appearance={appearance} session={session}/>

  function nav({path:target,name,icon:Icon}: typeof overview) {
    return <a key={target} href={target} aria-current={target===path ? "page" : undefined}>
      <Icon size={18}/>{name}
    </a>
  }
  const sidebar = <nav aria-label="Workspace">
    <div className="flex items-center justify-between mb-8"><Brand/>
      <button className="icon mobile" aria-label="Close navigation" onClick={()=>drawer.current?.close()}><X/></button>
    </div>
    {nav(overview)}
    <h2 className="eyebrow">Research tools</h2>
    {modules.map(nav)}
    <div className="grow"/>
    <hr/>
    {tools.map(nav)}
    <button disabled={session.busy} onClick={()=>session.run("logout")}><LogOut size={18}/>Sign out</button>
  </nav>
  return <div className="shell" onClick={route}>
    <a className="skip" href="#content">Skip to content</a>
    <aside className="desktop">{sidebar}</aside>
    <dialog ref={drawer} aria-label="Navigation">{sidebar}</dialog>
    <div className="min-w-0">
      <header>
        <button className="icon mobile" aria-label="Open navigation" onClick={()=>drawer.current?.showModal()}><Menu/></button>
        <span className="truncate">{title}</span>
        <div className="connected"><span/>Connected</div><ThemePicker {...appearance}/>
      </header>
      <main id="content" ref={content} tabIndex={-1}>
        {path === "/" ? <Dashboard health={session.health}/> :
          <Details path={path} health={session.health} appearance={appearance}/>}
      </main>
    </div>
  </div>
}

createRoot(document.getElementById("root")!).render(<App/>)
