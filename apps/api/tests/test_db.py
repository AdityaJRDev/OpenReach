import sqlite3

import pytest
from pydantic import ValidationError
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError, OperationalError

from app.core.config import ROOT, Settings
from app.db.database import Database


@pytest.mark.parametrize("override", [
    {"api_host": "0.0.0.0"}, {"api_host": "localhost"}, {"web_host": "192.168.0.1"},
    {"api_port": 3000}, {"api_port": 0}, {"web_port": 65536},
    {"busy_timeout_ms": -1}, {"mode": "external"}, {"data_dir": ROOT}, {"foo": 1},
])
def test_bad_settings(override):
    with pytest.raises(ValidationError):
        Settings(**override)


def test_defaults_and_environment(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert Settings().directory == ROOT / "data"
    assert Settings().authority == "127.0.0.1:8765"
    monkeypatch.setenv("OPENREACH_API_PORT", "9010")
    assert Settings.from_env().origin == "http://127.0.0.1:9010"
    monkeypatch.setenv("OPENREACH_API_HOST", "0.0.0.0")
    with pytest.raises(ValidationError):
        Settings.from_env()


def test_fresh_upgrade_repeat_and_connections(settings):
    db = Database(settings)
    try:
        assert not settings.directory.exists()
        db.initialize()
        db.initialize()
        assert set(inspect(db.engine).get_table_names()) == {"alembic_version", "workspaces"}
        with db.engine.connect() as a, db.engine.connect() as b:
            for connection in a, b:
                sql = connection.exec_driver_sql
                assert sql("PRAGMA journal_mode").scalar() == "wal"
                assert sql("PRAGMA foreign_keys").scalar() == 1
                assert sql("PRAGMA busy_timeout").scalar() == settings.busy_timeout_ms
                assert sql("SELECT version_num FROM alembic_version").scalar() == "0001"
                sql("CREATE TEMP TABLE parent (id INTEGER PRIMARY KEY)")
                sql("CREATE TEMP TABLE child (parent_id INTEGER REFERENCES parent(id))")
                with pytest.raises(IntegrityError):
                    sql("INSERT INTO child VALUES (42)")
        db.close()
        with db.engine.connect() as fresh:
            assert fresh.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
    finally:
        db.close()


def test_commit_rollback_restart(settings):
    db = Database(settings)
    insert = text("INSERT INTO workspaces(id,name,created_at,updated_at) "
                  "VALUES(:id,:name,:stamp,:stamp)")
    row = dict(id="6b65a9c9-4879-4865-8953-86fcc657f165", name="Example",
               stamp="2026-01-01T00:00:00Z")
    try:
        db.initialize()
        with db.transaction() as session:
            session.execute(insert, row)
        with pytest.raises(IntegrityError):
            with db.transaction() as session:
                session.execute(text("UPDATE workspaces SET name='lost'"))
                session.execute(insert, row)
        db.close()
        db.initialize()
        with db.transaction() as session:
            assert session.execute(text("SELECT name FROM workspaces")).scalar_one() == "Example"
    finally:
        db.close()


def test_migration_failure_rolls_back(settings, monkeypatch):
    db = Database(settings)
    def broken(cfg, revision):
        cfg.attributes["connection"].exec_driver_sql("CREATE TABLE partial (id INT)")
        raise RuntimeError("migration failed")

    monkeypatch.setattr("app.db.database.command.upgrade", broken)
    try:
        with pytest.raises(RuntimeError):
            db.initialize()
        assert not inspect(db.engine).get_table_names()
    finally:
        db.close()


def test_unrecognized_db_preserved(settings):
    db = Database(settings)
    settings.directory.mkdir()
    conn = sqlite3.connect(settings.directory / "openreach.sqlite3")
    conn.execute("CREATE TABLE existing (id INT)")
    conn.close()
    try:
        with pytest.raises(OperationalError):
            db.initialize()
        assert inspect(db.engine).get_table_names() == ["existing"]
    finally:
        db.close()


def test_busy_writer_is_bounded_and_rolled_back(settings):
    db = Database(settings.model_copy(update={"busy_timeout_ms": 100}))
    try:
        db.initialize()
        with db.transaction() as first:
            first.execute(text("UPDATE workspaces SET name='locked'"))
            with pytest.raises(OperationalError, match="database is locked"):
                with db.transaction() as second:
                    second.execute(text("UPDATE workspaces SET name='other'"))
        db.check()
    finally:
        db.close()


def test_migration_round_trip_on_disposable_database(settings):
    from alembic import command
    from alembic.config import Config
    from app.db.database import MIGRATIONS

    db = Database(settings)
    try:
        db.initialize()
        with db.engine.begin() as conn:
            cfg = Config()
            cfg.set_main_option("script_location", str(MIGRATIONS).replace("%", "%%"))
            cfg.attributes["connection"] = conn
            command.downgrade(cfg, "base")
            assert "workspaces" not in inspect(conn).get_table_names()
            command.upgrade(cfg, "head")
        db.check()
    finally:
        db.close()
