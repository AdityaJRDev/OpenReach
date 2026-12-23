import pytest

from app import web


@pytest.fixture
def dist(monkeypatch, tmp_path):
    folder = tmp_path / "dist"
    (folder / "assets").mkdir(parents=True)
    (folder / "index.html").write_text("<html>shell</html>")
    (folder / "assets" / "entry-123.js").write_text("/* app */")
    (folder / "assets" / "private.map").write_text("not public")
    monkeypatch.setattr(web, "DIST", folder)


def test_static_boundary(run_api, dist, settings):
    async def case(client, _):
        html = {"accept": "text/html"}
        for path in web.PAGES:
            page = await client.get(path, headers=html)
            assert page.text == "<html>shell</html>"
            assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
            assert page.headers["cache-control"] == "no-store"
        assert (await client.get("/settings")).status_code == 404
        assert (await client.get("/assets/entry-123.js")).text == "/* app */"
        for path in ("/api", "/api/v1", "/api/v1/no", "/api/v10", "/assets/no.js",
                     "/assets/private.map", "/.env", "/s%79stem", "/index.html",
                     "/assets/%2e%2e/index.html", "/unknown"):
            response = await client.get(path, headers=html)
            assert response.status_code == 404
            assert response.json()["error"]["code"] == "NOT_FOUND"
        assert (await client.get("/api/v1/session", headers=html)).status_code == 401
        assert (await client.get("/", headers={**html, "host": "bad"})).status_code == 403
        for path in ("/", "/api/v1/health"):
            response = await client.post(path, headers={**html, "origin": settings.origin})
            assert response.status_code in (404, 405)
            assert response.json()["error"]
    run_api(case)


def test_only_local_production_serves_files(run_api, dist, settings):
    async def case(client, _):
        assert (await client.get("/", headers={"accept": "text/html"})).status_code == 404
        assert (await client.get("/assets/entry-123.js")).status_code == 404
    run_api(case, config=settings.model_copy(update={"mode": "development"}))
