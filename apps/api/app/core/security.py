"""Single-worker, single-user authentication for the local API."""
import hashlib
import secrets
import time
from pathlib import Path

from fastapi import HTTPException, Request

COOKIE = "openreach_session"
SESSION_SECONDS = 8 * 3600
PAIR_SECONDS = 300
SESSION_PATH = "/api/v1/session"


def digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class Sessions:
    def __init__(self, directory: Path):
        self.verifier = directory / ".secrets" / "pairing"
        self.clear()

    def issue(self) -> str:
        """Only called from the user's local interactive terminal."""
        token = secrets.token_urlsafe(32)
        self.verifier.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.verifier.write_text(f"{int(time.time())} {digest(token)}", encoding="ascii")
        return token

    def exchange(self, authorization: str) -> str:
        # Synchronous within one event loop. Never yield between check and consume.
        try:
            created, expected = self.verifier.read_text(encoding="ascii").split()
            valid = (
                0 <= time.time() - int(created) < PAIR_SECONDS
                and authorization.startswith("Bearer ")
                and secrets.compare_digest(expected.encode(), digest(authorization[7:]).encode())
            )
            if valid:
                self.verifier.write_bytes(b"")
        except (OSError, ValueError):
            valid = False
        if not valid:
            raise HTTPException(401)
        session = secrets.token_urlsafe(32)
        self.session_hash = digest(session)
        self.csrf = secrets.token_urlsafe(32)
        self.expires = time.monotonic() + SESSION_SECONDS
        return session

    def clear(self):
        self.session_hash = None
        self.csrf = None
        self.expires = 0

    def require(self, request: Request):
        token = request.cookies.get(COOKIE, "")
        if not self.session_hash or not secrets.compare_digest(self.session_hash, digest(token)):
            raise HTTPException(401)
        if time.monotonic() >= self.expires:
            self.clear()
            raise HTTPException(401)
        if request.method not in {"GET", "HEAD"}:
            supplied = request.headers.getlist("x-csrf-token")
            if len(supplied) != 1 or not secrets.compare_digest(supplied[0].encode(), self.csrf.encode()):
                raise HTTPException(403)


async def authenticate(request: Request):
    route = request.scope["route"]
    if getattr(route.endpoint, "public", False):
        return
    request.app.state.sessions.require(request)


def public(endpoint):
    endpoint.public = True
    return endpoint
