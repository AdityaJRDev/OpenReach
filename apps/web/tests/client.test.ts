import test from "node:test"
import assert from "node:assert/strict"
import { api, ApiError } from "../src/api.ts"
import { addresses, guard } from "../boundary.ts"
import type { IncomingMessage } from "node:http"

const token = "x".repeat(43)

test("fixed relative endpoints, bearer exchange, cookie confirmation and CSRF logout", async t => {
  const calls: [string, RequestInit][] = []
  t.mock.method(globalThis, "fetch", async (path: string, options: RequestInit) => {
    calls.push([path, options])
    switch (options.method) {
      case "POST": return Response.json({csrf_token:token}, {status:201})
      case "DELETE": return new Response(null,{status:204})
      default: return Response.json(path.endsWith("/session") ? {csrf_token:token} : {version:"0.1.0",db:"ok"})
    }
  })
  assert.deepEqual(await api.health(), {version:"0.1.0",db:"ok"})
  assert.equal(await api.pair(token),token)
  assert.equal(await api.current(),token)
  await api.logout(token)
  assert.deepEqual(calls.map(([p,o])=>[p,o.method,o.headers]),[
    ["/api/v1/health","GET",undefined],
    ["/api/v1/session","POST",{Authorization:"Bearer "+token}],
    ["/api/v1/session","GET",undefined],
    ["/api/v1/session","DELETE",{"X-CSRF-Token":token}],
  ])
  for (const [,o] of calls) {
    assert.equal(o.credentials,"same-origin")
    assert.equal(o.redirect,"error")
    assert.equal(o.cache,"no-store")
    assert.equal(o.body,undefined)
  }
})

test("invalid credentials cannot be sent", async t => {
  const fetch = t.mock.method(globalThis, "fetch", () => {throw Error()})
  await assert.rejects(api.pair("short"), {status:401})
  await assert.rejects(api.logout(token+" "), {status:403})
  assert.equal(fetch.mock.callCount(),0)
})

test("failed requests preserve only the status, including expired sessions", async t => {
  for (const status of [401,403,503]) {
    const mock = t.mock.method(globalThis, "fetch", () => Response.json({detail:token},{status}))
    await assert.rejects(api.current(), e => e instanceof ApiError && e.status===status && !e.message.includes(token))
    mock.mock.restore()
  }
  t.mock.method(globalThis,"fetch",()=>Promise.reject(new Error(token)))
  await assert.rejects(api.current(),{status:0, message:"Local request failed"})
})

test("malformed health and session responses fail closed", async t => {
  t.mock.method(globalThis,"fetch",()=>Response.json({db:"failed",csrf_token:"bad"}))
  await assert.rejects(api.health(), {status:502})
  await assert.rejects(api.current(), {status:502})
})

test("development configuration rejects overrides outside the loopback contract",()=>{
  assert.deepEqual(addresses({}),{host:"127.0.0.1",web:3000,api:8765})
  for (const [key,value] of Object.entries({
    OPENREACH_API_HOST:"0.0.0.0", OPENREACH_WEB_HOST:"localhost", OPENREACH_API_PORT:"3000", OPENREACH_WEB_PORT:"123456",
  })) assert.throws(()=>addresses({[key]:value}))
})

test("development boundary blocks host confusion, ambiguous paths and private files",()=>{
  const host = "127.0.0.1:3000"
  const check = (url:string,extra={})=>guard({url,method:"GET",headers:{host},headersDistinct:{},
    socket:{remoteAddress:"127.0.0.1"},...extra} as IncomingMessage, host)
  for (const path of ["/","/settings","/api/v1","/api/v1/health","/src/main.tsx"]) assert.equal(check(path),0)
  for (const path of ["/api","/api/v10","/api/v1//x","/api/v1/%2e%2e","/api/v1?x","/api/v1/../info",
    "/api/v1\\bad","/.env","/@fs/secret","//evil","/src/../private","/package.json"])
    assert.notEqual(check(path),0,path)
  for (const extra of [{headers:{host:"evil"}},{headers:{host,origin:"null"}},{method:"POST"},
    {headersDistinct:{host:[host,host]}},{socket:{remoteAddress:"::1"}}])
    assert.equal(check("/api/v1/session",extra),403)
})
