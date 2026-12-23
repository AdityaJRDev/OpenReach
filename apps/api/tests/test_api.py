import logging
import time
from uuid import UUID

import pytest
from sqlalchemy import text

from app.core.security import COOKIE, PAIR_SECONDS
from app.main import create_app

HEALTH = "/api/v1/health"
SESSION = "/api/v1/session"
ORIGIN = "http://127.0.0.1:8765"


def denied(response, status):
    assert response.status_code == status, response.text
    body = response.json()["error"]
    assert set(body) == {"code", "message", "request_id"}
    assert str(UUID(body["request_id"])) == response.headers["x-request-id"]
    assert "access-control-allow-origin" not in response.headers


async def login(client, app, origin=ORIGIN):
    token = app.state.sessions.issue()
    assert token not in app.state.sessions.verifier.read_text()
    headers = {"Authorization": "Bearer " + token, "Origin": origin}
    response = await client.post(SESSION, headers=headers)
    assert response.status_code == 201, response.text
    assert "HttpOnly" in response.headers["set-cookie"]
    assert "SameSite=strict" in response.headers["set-cookie"]
    assert "Path=/api/v1" in response.headers["set-cookie"]
    assert response.headers["cache-control"] == "no-store"
    assert token not in response.text
    denied(await client.post(SESSION, headers=headers), 401)
    return response.json()["csrf_token"]


def test_health_and_safe_errors(run_api):
    async def case(client, app):
        a = await client.get(HEALTH, headers={"x-request-id": "not-trusted"})
        assert a.json() == {"version": "0.1.0", "db": "ok"}
        assert a.headers["x-request-id"] != "not-trusted"
        assert a.headers["x-request-id"] != (await client.get(HEALTH)).headers["x-request-id"]
        denied(await client.get("/", headers={"accept": "application/json"}), 404)
        for route in ("/docs", "/openapi.json", "/api/unknown", HEALTH + "/"):
            denied(await client.get(route, headers={"accept": "text/html"}), 404)
        denied(await client.post(HEALTH, headers={"origin": ORIGIN}), 405)
        denied(await client.get(HEALTH + "?secret=value"), 422)
        denied(await client.post(SESSION, headers={"origin": ORIGIN}, content=b"x"), 413)
        denied(await client.get(HEALTH, headers={"transfer-encoding":"chunked"}), 413)
        with app.state.db.transaction() as session:
            session.execute(text("UPDATE alembic_version SET version_num='wrong'"))
        denied(await client.get(HEALTH), 503)
        with app.state.db.transaction() as session:
            session.execute(text("DROP TABLE alembic_version"))
        denied(await client.get(HEALTH), 503)
    run_api(case)


@pytest.mark.parametrize("headers", [
    {"Host": "other.test:8765"}, {"Host": "127.0.0.1:3000"},
    {"Host": "127.0.0.1:8765.other.test"}, {"Origin": "null"},
    {"Origin": ORIGIN + ".invalid"}, {"Origin": "http://localhost:8765"},
    {"Origin": "http://127.0.0.1:3000"}, {"Sec-Fetch-Site": "cross-site"},
    [("host","127.0.0.1:8765"), ("host","other.test")],
    [("origin",ORIGIN), ("origin",ORIGIN)],
])
def test_header_guards(run_api, headers):
    async def case(client, app):
        denied(await client.get(HEALTH, headers=headers), 403)
    run_api(case)


def test_nonlocal_and_forwarded(run_api):
    async def case(client, app):
        denied(await client.get(HEALTH, headers={"X-Forwarded-For": "127.0.0.1"}), 403)
    run_api(case, host="192.0.2.1")


def test_session_and_csrf(run_api):
    async def case(client, app):
        denied(await client.get(SESSION), 401)
        denied(await client.post(SESSION), 403)
        denied(await client.post(SESSION, headers={"Origin": ORIGIN}), 401)
        bad = {"Origin": ORIGIN, "Authorization": "Bearer guessed"}
        denied(await client.post(SESSION, headers=bad), 401)
        csrf = await login(client, app)
        assert (await client.get(SESSION)).json() == {"csrf_token": csrf}
        denied(await client.delete(SESSION, headers={"Origin": ORIGIN}), 403)
        denied(await client.delete(SESSION, headers={"x-csrf-token": csrf}), 403)
        denied(await client.delete(SESSION, headers={"Origin": ORIGIN, "x-csrf-token": "wrong"}), 403)
        denied(await client.delete(SESSION, headers={"Origin": "null", "x-csrf-token": csrf}), 403)
        active = client.cookies[COOKIE]
        denied(await client.get(SESSION, headers={"cookie": COOKIE + "=fake"}), 401)
        result = await client.delete(SESSION, headers={"origin": ORIGIN, "x-csrf-token": csrf})
        assert result.status_code == 204 and COOKIE not in client.cookies
        denied(await client.get(SESSION, headers={"cookie": COOKIE + "=" + active}), 401)
    run_api(case)


def test_expiry_and_rotation(run_api):
    async def case(client, app):
        sessions = app.state.sessions
        token = sessions.issue()
        verifier = sessions.verifier
        verifier.write_text(f"{int(time.time()) - PAIR_SECONDS} " + verifier.read_text().split()[1])
        denied(await client.post(SESSION, headers={"origin": ORIGIN,
                                                   "authorization": "Bearer " + token}), 401)
        first = await login(client, app)
        old = client.cookies[COOKIE]
        assert first != await login(client, app)
        denied(await client.get(SESSION, headers={"cookie": COOKIE + "=" + old}), 401)
        sessions.expires = 0
        denied(await client.get(SESSION), 401)
    run_api(case)


def test_development_origin(run_api, settings):
    async def case(client, app):
        denied(await client.get(HEALTH, headers={"Origin": ORIGIN}), 403)
        await login(client, app, "http://127.0.0.1:3000")
    run_api(case, config=settings.model_copy(update={"mode": "development"}))


def test_redacted_failure(run_api, caplog):
    caplog.set_level(logging.INFO, logger="openreach")
    async def case(client, app):
        def broken():
            raise ValueError("sensitive-exception")
        app.state.db.check = broken
        response = await client.get(HEALTH, headers={"authorization": "Bearer sensitive-header"})
        denied(response, 500)
        messages = [r.getMessage() for r in caplog.records if r.name == "openreach"]
        assert messages == ["request_id=" + response.headers["x-request-id"] + " status=500"]
        assert "sensitive-" not in str(messages) + response.text
    run_api(case)


def test_openapi(settings):
    schema = create_app(settings).openapi()
    assert set(schema["paths"]) == {HEALTH, SESSION}
    assert set(schema["paths"][SESSION]) == {"get", "post", "delete"}
    assert schema["paths"][SESSION]["delete"]["security"] == [
        {"APIKeyCookie": [], "APIKeyHeader": []}
    ]


def test_cli_rejects_redirected_pairing(monkeypatch, tmp_path, capsys):
    from app.__main__ import main

    monkeypatch.setenv("OPENREACH_DATA_DIR", str(tmp_path))
    monkeypatch.setattr("sys.argv", ["app", "pair"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert not capsys.readouterr().out
    assert not (tmp_path / ".secrets").exists()


def test_cli_server_defaults(settings):
    from app.__main__ import local_server

    config = local_server(settings).config
    assert (config.host, config.port, config.workers) == ("127.0.0.1", 8765, 1)
    assert not config.access_log and not config.proxy_headers
    assert config.ws == "none"


def test_restart_pairing_code_supersedes_previous(run_api):
    async def case(client, app):
        previous = app.state.sessions.issue()
        current = app.state.sessions.issue()
        headers = {"origin": ORIGIN, "authorization": "Bearer " + previous}
        denied(await client.post(SESSION, headers=headers), 401)
        headers["authorization"] = "Bearer " + current
        assert (await client.post(SESSION, headers=headers)).status_code == 201
    run_api(case)


def test_authentication_is_default_and_validation_is_safe(run_api):
    async def case(client, app):
        @app.post("/api/v1/test-only/{number}")
        async def mutation(number: int):
            return {"number": number}

        path = "/api/v1/test-only/"
        origin = {"origin": ORIGIN}
        denied(await client.post(path + "1", headers=origin), 401)
        csrf = await login(client, app)
        denied(await client.post(path + "1", headers=origin), 403)
        valid = {**origin, "X-CSRF-Token": csrf}
        denied(await client.post(path + "1", headers=list(valid.items()) +
                                 [("x-csrf-token", csrf)]), 403)
        assert (await client.post(path + "1", headers=valid)).json() == {"number": 1}
        failed = await client.post(path + "sensitive-input", headers=valid)
        denied(failed, 422)
        assert "sensitive-input" not in failed.text
    run_api(case)


def test_restart_revokes_session(run_api):
    tokens = []

    async def create(client, app):
        await login(client, app)
        tokens.append(client.cookies[COOKIE])

    async def check(client, app):
        denied(await client.get(SESSION, headers={"Cookie": COOKIE + "=" + tokens[0]}), 401)

    run_api(create)
    run_api(check)


def test_reject_duplicate_credentials(run_api):
    async def case(client, app):
        token = app.state.sessions.issue()
        headers = [("origin", ORIGIN), ("authorization", "Bearer " + token)]
        denied(await client.post(SESSION, headers=headers + [headers[-1]]), 401)
        denied(await client.get(SESSION, headers=[("cookie", "a=b"), ("cookie", "c=d")]), 400)
    run_api(case)
