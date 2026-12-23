"""One real loopback startup with a fresh temporary DB. Run from repository root."""
import time

start = time.perf_counter()

import asyncio
import ctypes
import sys
import tempfile
from ctypes import wintypes
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.__main__ import local_server
from app.core.config import ROOT, Settings
from app.core.security import Sessions


def working_set():
    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
            (key, ctypes.c_size_t) for key in
            ("peak", "current", "peak_paged", "paged", "peak_nonpaged", "nonpaged",
             "pagefile", "peak_pagefile")
        ]

    info = Counters()
    info.cb = ctypes.sizeof(info)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(
        wintypes.HANDLE(-1), ctypes.byref(info), info.cb
    ):
        raise ctypes.WinError()
    return info.current, info.peak


async def smoke(directory):
    settings = Settings(data_dir=directory)
    server = local_server(settings)
    task = asyncio.create_task(server.serve())
    try:
        async with asyncio.timeout(15):
            while not server.started:
                if task.done():
                    await task
                    raise RuntimeError("Server did not start")
                await asyncio.sleep(0.005)
        bound = [sock.getsockname() for listener in server.servers for sock in listener.sockets]
        assert bound == [("127.0.0.1", 8765)], bound
        ready = time.perf_counter()
        async with httpx.AsyncClient(base_url=settings.origin, trust_env=False, timeout=4) as client:
            result = await client.get("/api/v1/health")
            healthy = time.perf_counter()
            assert result.status_code == 200 and result.json()["db"] == "ok"
            forged = await client.get("/api/v1/health", headers={"Host": "invalid.test"})
            assert forged.status_code == 403
            code = Sessions(directory).issue()
            headers = {"Origin": settings.origin, "Authorization": "Bearer " + code}
            paired = await client.post("/api/v1/session", headers=headers)
            assert paired.status_code == 201
            logout = await client.delete("/api/v1/session", headers={
                "Origin": settings.origin, "X-CSRF-Token": paired.json()["csrf_token"],
            })
            assert logout.status_code == 204
            assert (await client.get("/api/v1/session")).status_code == 401
            print("bound", bound, "ready_ms", round(1000 * (ready - start)),
                  "first_health_ms", round(1000 * (healthy - start)))
            if sys.platform == "win32":
                print("combined server + client working set bytes (current, peak)", working_set())
    finally:
        server.should_exit = True
        await task


if __name__ == "__main__":
    temp = ROOT / ".cache" / "tmp"
    temp.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=temp) as folder:
        asyncio.run(smoke(Path(folder)))
    print("Loopback smoke passed, server shut down and disposable database removed.")
