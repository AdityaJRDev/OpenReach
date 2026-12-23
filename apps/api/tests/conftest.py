import asyncio
import sys
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path):
    return Settings(data_dir=tmp_path / "test-data")


@pytest.fixture
def run_api(settings):
    def run(case, *, host="127.0.0.1", config=settings):
        async def scenario():
            app = create_app(config)
            transport = httpx.ASGITransport(app=app, client=(host, 32100))
            async with app.router.lifespan_context(app):
                async with httpx.AsyncClient(transport=transport,
                                             base_url="http://" + config.authority,
                                             trust_env=False) as client:
                    await case(client, app)
        asyncio.run(scenario())
    return run
