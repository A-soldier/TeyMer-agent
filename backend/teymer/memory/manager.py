"""记忆存储与检索（SQLite 事实后端）。"""

from __future__ import annotations

import datetime
import os
import sqlite3
from pathlib import Path

from teymer.config.app_config import AppConfig, get_app_config
from teymer.memory.backends import HonchoBackend, Mem0Backend, MemoryBackend


def _memory_db_path(app_config: AppConfig | None = None) -> Path:
    config = app_config or get_app_config()
    if config.database.sqlite_path:
        p = Path(config.database.sqlite_path)
        if p.is_absolute():
            return p
    home = os.environ.get("TEYMER_HOME") or os.environ.get("TEYMER_HOME")
    base = Path(home) if home else Path.cwd() / ".teymer"
    return base / "memory.db"


class MemoryManager(MemoryBackend):
    """事实的确定性读写：只存稳定、描述性的用户级事实。"""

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
                "CREATE TABLE IF NOT EXISTS memory_facts ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, fact TEXT, created_at TEXT)"
            )

    def add_fact(self, user_id: str, fact: str) -> None:
        fact = fact.strip()
        if not fact:
            return
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO memory_facts (user_id, fact, created_at) VALUES (?,?,?)",
                (user_id, fact, datetime.datetime.now(datetime.timezone.utc).isoformat()),
            )

    def list_facts(self, user_id: str | None = None) -> list[str]:
        with self._conn() as conn:
            if user_id is None:
                rows = conn.execute("SELECT fact FROM memory_facts ORDER BY id").fetchall()
            else:
                rows = conn.execute("SELECT fact FROM memory_facts WHERE user_id=? ORDER BY id", (user_id,)).fetchall()
        return [r[0] for r in rows]

    def get_context(self, user_id: str) -> str:
        facts = self.list_facts(user_id)
        if not facts:
            return ""
        return "关于该用户已知的偏好与背景：\n" + "\n".join(f"- {f}" for f in facts)

    def search(self, query: str, user_id: str | None = None, top_k: int = 5) -> list[str]:
        terms = [t for t in query.lower().split() if len(t) > 1]
        facts = self.list_facts(user_id)
        if not terms:
            return facts[:top_k]
        scored = sorted(facts, key=lambda f: sum(t in f.lower() for t in terms), reverse=True)
        return [f for f in scored if any(t in f.lower() for t in terms)][:top_k]

    def clear(self) -> None:
        with self._conn() as conn:
            conn.execute("DELETE FROM memory_facts")


_manager: MemoryBackend | None = None


def get_memory_manager(app_config: AppConfig | None = None) -> MemoryBackend:
    global _manager
    if _manager is None:
        config = app_config or get_app_config()
        backend = config.memory.backend
        if backend == "mem0":
            _manager = Mem0Backend()
        elif backend == "honcho":
            _manager = HonchoBackend()
        else:
            _manager = MemoryManager(_memory_db_path(app_config))
    return _manager


def set_memory_manager(manager: MemoryBackend | None) -> None:
    """测试注入用。"""
    global _manager
    _manager = manager
