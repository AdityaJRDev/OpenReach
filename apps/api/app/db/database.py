import sqlite3
from contextlib import contextmanager
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, create_engine, event, inspect
from sqlalchemy.orm import sessionmaker

from ..core.config import Settings

MIGRATIONS = Path(__file__).resolve().parents[2] / "migrations"
REVISION = "0001"


class Database:
    def __init__(self, settings: Settings):
        self.directory = settings.directory
        self.engine = create_engine(
            URL.create("sqlite", database=str(self.directory / "openreach.sqlite3")),
            connect_args={"check_same_thread": False, "autocommit": sqlite3.LEGACY_TRANSACTION_CONTROL},
            hide_parameters=True, pool_size=2, max_overflow=0,
            pool_timeout=settings.busy_timeout_ms / 1000,
        )
        self.sessions = sessionmaker(self.engine, expire_on_commit=False)

        @event.listens_for(self.engine, "connect")
        def configure(db, _):
            # Leave PRAGMAs outside transactions and explicitly begin even DDL.
            db.isolation_level = None
            db.execute(f"PRAGMA busy_timeout={settings.busy_timeout_ms}")
            db.execute("PRAGMA foreign_keys=ON")
            if db.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                raise RuntimeError("Foreign keys unavailable")
            if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                raise RuntimeError("WAL unavailable")

        @event.listens_for(self.engine, "begin")
        def begin(connection):
            connection.exec_driver_sql("BEGIN")

    def initialize(self):
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        with self.engine.begin() as connection:
            tables = set(inspect(connection).get_table_names())
            if not tables:
                cfg = Config()
                cfg.set_main_option("script_location", str(MIGRATIONS).replace("%", "%%"))
                cfg.attributes["connection"] = connection
                command.upgrade(cfg, "head")
            self._check(connection)

    @staticmethod
    def _check(connection):
        versions = connection.exec_driver_sql("SELECT version_num FROM alembic_version").scalars().all()
        if versions != [REVISION]:
            raise RuntimeError("Unexpected database revision")
        connection.exec_driver_sql("SELECT id, name, profile, retention_days FROM workspaces LIMIT 0")

    def check(self):
        with self.engine.connect() as connection:
            self._check(connection)

    @contextmanager
    def transaction(self):
        with self.sessions.begin() as session:
            yield session

    def close(self):
        self.engine.dispose()
