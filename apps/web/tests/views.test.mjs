import { after, test } from "node:test"
import assert from "node:assert/strict"
import { createElement } from "react"
import { renderToStaticMarkup } from "react-dom/server"
import { createServer } from "vite"

// Use the installed TSX transformer without starting another listener or shipping SSR.
const server = await createServer({ server: { middlewareMode: true, watch: null, ws: false },
  optimizeDeps: { noDiscovery: true }, logLevel: "silent" })
after(() => server.close())
const { Pairing, Dashboard, Details, modules } = await server.ssrLoadModule("/src/pages.tsx")
const appearance = { theme: "system", setTheme() {} }
const health = { db: "ok", version: "0.1.0" }
const render = (page, props) => renderToStaticMarkup(createElement(page, {appearance, health, ...props}))

test("pairing uses a labelled password field and provides local instructions", () => {
  const html = render(Pairing,{session:{phase:"pair",health,message:"Session ended"}})
  assert.match(html, /for="code"/)
  assert.match(html, /type="password"/)
  assert.match(html, /app pair/)
  assert.match(html, /Session ended/)
  for (const mode of ["light","system","dark"]) assert.ok(html.includes(mode+" theme"))
})

test("disconnected and pending views do not expose a pairing form or active dashboard", () => {
  for (const phase of ["loading","error"]) {
    const html = render(Pairing,{session:{phase,message:"Sign-out unconfirmed"}})
    assert.doesNotMatch(html, /<form|Welcome to OpenReach/)
    assert.match(html, phase === "loading" ? /Checking local session/ : /Sign-out unconfirmed/)
  }
})

test("dashboard shows the session and database state and eight distinct planned pages", () => {
  const html = render(Dashboard,{})
  assert.match(html, /Healthy/)
  assert.match(html, /Paired/)
  assert.equal(new Set(modules.map(item => item.path)).size,8)
  for (const {path,name} of modules) {
    assert.ok(html.includes('href="'+path+'"'))
    const page = render(Details,{path})
    assert.ok(page.includes(name))
    assert.match(page,/tool is planned/)
  }
  assert.match(render(Details,{path:"/settings"}), /Appearance/)
})
