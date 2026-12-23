"""Serve only public build output. Never route a failed API operation to the SPA."""
import re
from pathlib import Path

from fastapi import Request
from starlette.responses import FileResponse

from .core.config import ROOT

DIST = ROOT / "apps" / "web" / "dist"
PAGES = {
    "/", "/settings", "/system", "/problem-radar", "/idea-validator",
    "/competitor-intelligence", "/customer-discovery", "/ai-reply-studio",
    "/research-reports", "/automation-center", "/opportunity-crm",
}
ASSET = re.compile(r"/assets/[A-Za-z0-9_-]+\.(?:css|js)")
CONTENT_TYPES = {".css": "text/css", ".js": "text/javascript", ".html": "text/html",
                 ".txt": "text/plain"}


def public_file(request: Request) -> FileResponse | None:
    if request.method not in {"GET", "HEAD"}:
        return None
    path = request.scope["path"]
    if request.scope.get("raw_path", path.encode()) != path.encode():
        return None
    if path in PAGES:
        accept = request.headers.get("accept", "").lower().split(",")
        if not any(item.strip().split(";")[0] == "text/html" for item in accept):
            return None
        file = DIST / "index.html"
    elif ASSET.fullmatch(path) or path == "/notices.txt":
        file = DIST / path[1:]
    else:
        return None
    if file.resolve() != file or not file.is_file():
        return None
    return FileResponse(file, media_type=CONTENT_TYPES[file.suffix], headers={
        "Content-Security-Policy": "default-src 'self'; object-src 'none'; base-uri 'none'; "
                                   "frame-ancestors 'none'; form-action 'none'; connect-src 'self'",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
    })
