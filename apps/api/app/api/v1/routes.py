from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response, Security
from fastapi.security import APIKeyCookie, APIKeyHeader, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from ... import VERSION
from ...core.security import COOKIE, SESSION_SECONDS, public

router = APIRouter(prefix="/api/v1")
session_cookie = Security(APIKeyCookie(name=COOKIE, auto_error=False))
csrf_header = Security(APIKeyHeader(name="X-CSRF-Token", auto_error=False))
pairing = Security(HTTPBearer(auto_error=False))


class Health(BaseModel):
    version: str
    db: Literal["ok"]


class SessionInfo(BaseModel):
    csrf_token: str


@router.get("/health", responses={503: {"description": "Database unavailable"}})
@public
def health(request: Request) -> Health:
    try:
        request.app.state.db.check()
    except (SQLAlchemyError, RuntimeError):
        raise HTTPException(503) from None
    return Health(version=VERSION, db="ok")


@router.post("/session", status_code=201, dependencies=[pairing])
@public
async def bootstrap(request: Request, response: Response) -> SessionInfo:
    """Exchange a one-time Authorization bearer code with the configured Origin."""
    headers = request.headers.getlist("authorization")
    if len(headers) != 1:
        raise HTTPException(401)
    sessions = request.app.state.sessions
    token = sessions.exchange(headers[0])
    response.set_cookie(COOKIE, token, max_age=SESSION_SECONDS, httponly=True,
                        samesite="strict", path="/api/v1")
    return SessionInfo(csrf_token=sessions.csrf)


@router.get("/session", dependencies=[session_cookie])
async def current(request: Request) -> SessionInfo:
    return SessionInfo(csrf_token=request.app.state.sessions.csrf)


@router.delete("/session", status_code=204, dependencies=[session_cookie, csrf_header])
async def logout(request: Request) -> Response:
    request.app.state.sessions.clear()
    response = Response(status_code=204)
    response.delete_cookie(COOKIE, httponly=True, samesite="strict", path="/api/v1")
    return response
