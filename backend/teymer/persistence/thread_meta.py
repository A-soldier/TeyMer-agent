"""会话元数据存储（SQLite）。"""

from __future__ import annotations

import datetime
import os
import sqlite3
from pathlib import Path

from teymer.config.app_config import AppConfig, get_app_config


def _db_path(app_config: AppConfig | None = None) -> Path:
    config = app_config or get_app_config()
    if config.database.sqlite_path:
        p = Path(config.database.sqlite_path)
        if p.is_absolute():
            return p
    home = os.environ.get("TEYMER_HOME") or os.environ.get("TEYMER_HOME")
    base = Path(home) if home else Path.cwd() / ".teymer"
    return base / "state.db"


class ThreadMetaStore:
    """thread_id → 元数据（标题、状态、时间戳）。"""

    def __init__(self, db_path: str | os.PathLike):
        self.db_path = str(db_path)
        self._init()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _init(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS threads_meta ("
                "thread_id TEXT PRIMARY KEY, user_id TEXT, title TEXT, status TEXT, "
                "created_at TEXT, updated_at TEXT)"
            )

    def _now(self) -> str:
        return datetime.datetime.now(datetime.timezone.utc).isoformat()

    def upsert(self, thread_id: str, *, user_id: str | None = None, title: str | None = None, status: str = "active") -> None:
        now = self._now()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO threads_meta (thread_id, user_id, title, status, created_at, updated_at) "
                "VALUES (?,?,?,?,?,?) "
                "ON CONFLICT(thread_id) DO UPDATE SET title=COALESCE(?, title), status=?, updated_at=?",
                (thread_id, user_id, title, status, now, now, title, status, now),
            )

    def get(self, thread_id: str) -> dict | None:
        with self._conn() as conn:
            row = conn.execute("SELECT thread_id, user_id, title, status, created_at, updated_at FROM threads_meta WHERE thread_id=?", (thread_id,)).fetchone()
        if row is None:
            return None
        keys = ("thread_id", "user_id", "title", "status", "created_at", "updated_at")
        return dict(zip(keys, row))

    def list(self, user_id: str | None = None) -> list[dict]:
        with self._conn() as conn:
            if user_id is None:
                rows = conn.execute("SELECT thread_id, user_id, title, status, created_at, updated_at FROM threads_meta ORDER BY updated_at DESC").fetchall()
            else:
                rows = conn.execute("SELECT thread_id, user_id, title, status, created_at, updated_at FROM threads_meta WHERE user_id=? ORDER BY updated_at DESC", (user_id,)).fetchall()
        keys = ("thread_id", "user_id", "title", "status", "created_at", "updated_at")
        return [dict(zip(keys, r)) for r in rows]

    def delete(self, thread_id: str) -> None:
        with self._conn() as conn:
            conn.execute("DELETE FROM threads_meta WHERE thread_id=?", (thread_id,))


_store: ThreadMetaStore | None = None


def get_thread_store(app_config: AppConfig | None = None) -> ThreadMetaStore:
    global _store
    if _store is None:
        _store = ThreadMetaStore(_db_path(app_config))
    return _store
