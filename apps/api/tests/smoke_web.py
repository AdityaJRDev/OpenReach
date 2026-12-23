"""Real, sequential HTTP checks for the local build and the development proxy."""
import asyncio
import os
import re
import sys
import tempfile
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.__main__ import local_server
from app.core.config import ROOT, Settings
from app.core.security import Sessions

WEB = ROOT / "apps/web"
HTML = {"Accept": "text/html"}


async def check(client, settings):
    api = "/api/v1"
    session = api + "/session"
    home = await client.get("/settings", headers=HTML)
    assert home.status_code == 200 and '<div id="root">' in home.text, home.status_code
    scripts = re.findall(r'(?:src|href)="(/[^"]+)"', home.text)
    assert scripts
    visited = set()
    while scripts:
        path = scripts.pop()
        if path in visited:
            continue
        visited.add(path)
        assert len(visited) < 80 and not path.startswith("//")
        response = await client.get(path)
        assert response.status_code == 200 and "text/html" not in response.headers["content-type"], (path, response.status_code)
        if settings.mode == "development":
            scripts.extend(re.findall(r'(?:from|import)\s*["\'](/[^"\']+)["\']', response.text))
    if settings.mode == "development":
        assert any(path.startswith("/src/api.ts") for path in visited)
        assert any("react-dom" in path for path in visited)
    print("Checked", len(visited), "browser resources")
    for path in ("/assets/missing.js", "/api", "/api/v10/health", "/.env", "/@fs/secret", "/package.json"):
        assert (await client.get(path, headers=HTML)).status_code == 404, path
    for path in (api, api + "/unknown"):
        response = await client.get(path, headers=HTML)
        assert response.status_code == 404 and response.json()["error"]["request_id"]
    assert (await client.get(api + "/health")).json()["db"] == "ok"
    assert (await client.get("/", headers={"Host": "127.0.0.2:3000"})).status_code == 403
    assert (await client.get(api + "/health", headers={"Host": "evil.test"})).status_code == 403
    assert (await client.get(session)).status_code == 401
    origin = {"Origin": settings.origin}
    code = Sessions(settings.directory).issue()
    auth = {"Authorization": "Bearer " + code}
    assert (await client.post(session, headers={**auth, "Origin": "null"})).status_code == 403
    response = await client.post(session, headers={**origin, **auth})
    assert response.status_code == 201, response.status_code
    assert "HttpOnly" in response.headers["set-cookie"]
    assert (await client.post(session, headers={**origin, **auth})).status_code == 401
    assert (await client.get(session)).json() == response.json()
    assert (await client.delete(session, headers=origin)).status_code == 403
    logout = {**origin, "X-CSRF-Token": response.json()["csrf_token"]}
    assert (await client.delete(session, headers=logout)).status_code == 204
    assert (await client.get(session)).status_code == 401
    print(settings.mode, "deep link, assets, API boundaries, health, pairing, CSRF and logout passed")


async def run(mode, directory):
    settings = Settings(data_dir=directory, mode=mode)
    server = local_server(settings)
    task = asyncio.create_task(server.serve())
    vite = None
    try:
        async with asyncio.timeout(20):
            while not server.started:
                if task.done():
                    await task
                    raise RuntimeError("API failed to start")
                await asyncio.sleep(.01)
            if mode == "development":
                vite = await asyncio.create_subprocess_exec(
                    os.environ["OPENREACH_TEST_NODE"], "tests/serve.mjs", cwd=WEB,
                    stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                    env={k: v for k, v in os.environ.items() if not k.startswith("OPENREACH_")},
                )
                assert (await vite.stdout.readline()).strip() == b"ready"
        async with httpx.AsyncClient(base_url=settings.origin, trust_env=False) as client:
            await check(client, settings)
    finally:
        server.should_exit = True
        if vite is not None:
            vite.stdin.close()
            await vite.wait()
        await task


if __name__ == "__main__":
    for mode in ("local", "development"):
        with tempfile.TemporaryDirectory(dir=ROOT / ".cache/tmp") as tmp:
            asyncio.run(run(mode, Path(tmp)))
