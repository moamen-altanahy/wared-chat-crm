"""One tiny database layer that speaks PostgreSQL in production and SQLite in tests.

Every statement is written once with %s placeholders; the SQLite path rewrites
them to ? so the same SQL runs in both engines. Money is stored as integer
piastres, never as a float.
"""
import contextlib
import os
import sqlite3
import threading

def database_url() -> str:
    return os.environ.get("DATABASE_URL", "").strip()


def sqlite_path() -> str:
    return os.environ.get("SQLITE_PATH", "/tmp/wared.db")

_lock = threading.Lock()
_initialized = False


def using_postgres() -> bool:
    return database_url().startswith(("postgres://", "postgresql://"))


class Cursor:
    """A cursor that returns dicts and hides the placeholder difference."""

    def __init__(self, cur, pg: bool):
        self._cur = cur
        self._pg = pg

    def execute(self, sql: str, params=()):
        if not self._pg:
            sql = sql.replace("%s", "?")
        self._cur.execute(sql, params)
        return self

    def fetchall(self):
        return [dict(r) for r in self._cur.fetchall()]

    def fetchone(self):
        row = self._cur.fetchone()
        return dict(row) if row else None

    def scalar(self):
        row = self._cur.fetchone()
        if row is None:
            return None
        return list(row.values())[0] if isinstance(row, dict) else row[0]


@contextlib.contextmanager
def connection():
    if using_postgres():
        import psycopg2
        import psycopg2.extras

        conn = psycopg2.connect(database_url(), connect_timeout=10,
                                cursor_factory=psycopg2.extras.RealDictCursor)
        try:
            yield Cursor(conn.cursor(), True)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    else:
        conn = sqlite3.connect(sqlite_path(), timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        try:
            yield Cursor(conn.cursor(), False)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


SCHEMA = [
    """CREATE TABLE IF NOT EXISTS leads (
        id TEXT PRIMARY KEY, channel TEXT NOT NULL, handle TEXT NOT NULL, handle_key TEXT NOT NULL,
        name TEXT, company TEXT, language TEXT, intent TEXT, service TEXT, budget_hint TEXT,
        stage TEXT NOT NULL, score INTEGER NOT NULL DEFAULT 0, first_seen TEXT NOT NULL,
        last_seen TEXT NOT NULL, message_count INTEGER NOT NULL DEFAULT 0, replied_at TEXT)""",
    "CREATE UNIQUE INDEX IF NOT EXISTS leads_handle ON leads(handle_key)",
    """CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY, lead_id TEXT NOT NULL, direction TEXT NOT NULL, channel TEXT,
        body TEXT, created_at TEXT NOT NULL, external_ref TEXT)""",
    """CREATE TABLE IF NOT EXISTS events (
        id TEXT PRIMARY KEY, lead_id TEXT, kind TEXT NOT NULL, detail TEXT, created_at TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)""",
]


def init_db(force: bool = False) -> None:
    global _initialized
    with _lock:
        if _initialized and not force:
            return
        with connection() as cur:
            for stmt in SCHEMA:
                cur.execute(stmt)
        _initialized = True


def reset_cache() -> None:
    """Tests switch databases between cases; forget the initialised flag."""
    global _initialized
    _initialized = False
