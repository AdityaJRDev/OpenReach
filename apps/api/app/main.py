import logging
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from . import VERSION
from .api.v1.routes import router
from .core.config import Settings
from .core.security import Sessions, authenticate
from .db.database import Database
from .web import public_file

log = logging.getLogger("openreach")
ERRORS = {
    400: ("BAD_REQUEST", "Invalid request."),
    401: ("UNAUTHORIZED", "Local authentication required."),
    403: ("FORBIDDEN", "Request denied."),
    404: ("NOT_FOUND", "Resource not found."),
    405: ("METHOD_NOT_ALLOWED", "Method not allowed."),
    413: ("PAYLOAD_TOO_LARGE", "Request body not accepted."),
    422: ("VALIDATION_ERROR", "Request validation failed."),
    500: ("INTERNAL_ERROR", "Internal server error."),
    503: ("DATABASE_UNAVAILABLE", "Database unavailable."),
}


def error(request, status):
    code, message = ERRORS.get(status, ("REQUEST_ERROR", "Request failed."))
    return JSONResponse({"error": {"code": code, "message": message,
                                   "request_id": request.state.request_id}}, status_code=status)


def reject(request, settings):
    headers = request.headers
    if not request.client or request.client.host != "127.0.0.1":
        return 403
    if headers.getlist("host") != [settings.authority]:
        return 403
    if len(headers.getlist("cookie")) > 1:
        return 400
    origins = headers.getlist("origin")
    if (origins or request.method not in {"GET", "HEAD"}) and origins != [settings.origin]:
        return 403
    if headers.get("sec-fetch-site") in {"cross-site", "same-site"}:
        return 403
    if request.scope["query_string"]:
        return 422
    # No endpoint accepts bodies yet. Reject framing before parsing any input.
    if "transfer-encoding" in headers or headers.getlist("content-length") not in ([], ["0"]):
        return 413
    return None


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app):
        db = Database(settings)
        app.state.db = db
        app.state.sessions = Sessions(settings.directory)
        try:
            db.initialize()
            yield
        finally:
            app.state.sessions.clear()
            db.close()

    app = FastAPI(title="OpenReach", version=VERSION, lifespan=lifespan,
                  dependencies=[Depends(authenticate)], redirect_slashes=False,
                  docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def boundary(request: Request, call_next):
        request.state.request_id = str(uuid4())
        try:
            status = reject(request, settings)
            response = error(request, status) if status else None
            if response is None and settings.mode == "local":
                response = public_file(request)
            if response is None:
                response = await call_next(request)
        except Exception:
            # Never forward exception text, URLs, headers or user content to logs.
            response = error(request, 500)
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        log.info("request_id=%s status=%d", request.state.request_id, response.status_code)
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        response = error(request, exc.status_code)
        if exc.status_code == 405 and exc.headers and "Allow" in exc.headers:
            response.headers["Allow"] = exc.headers["Allow"]
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return error(request, 422)

    app.include_router(router)
    # OpenAPI lists alternative schemes as separate objects. Logout needs both.
    operation = app.openapi()["paths"]["/api/v1/session"]["delete"]
    operation["security"] = [{"APIKeyCookie": [], "APIKeyHeader": []}]
    return app
