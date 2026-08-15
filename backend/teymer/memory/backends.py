"""记忆后端抽象与第三方后端（mem0 / honcho）。"""

from __future__ import annotations

from abc import ABC, abstractmethod


class MemoryBackend(ABC):
    """记忆后端统一接口。"""

    @abstractmethod
    def add_fact(self, user_id: str, fact: str) -> None: ...

    @abstractmethod
    def list_facts(self, user_id: str | None = None) -> list[str]: ...

    @abstractmethod
    def get_context(self, user_id: str) -> str: ...

    @abstractmethod
    def search(self, query: str, user_id: str | None = None, top_k: int = 5) -> list[str]: ...

    def clear(self) -> None:  # pragma: no cover - 可选
        return None


class Mem0Backend(MemoryBackend):
    """mem0 后端（需安装 mem0ai 并配置）。未配置时优雅降级为空。"""

    def __init__(self):
        self._client = None
        try:
            from mem0 import Memory  # type: ignore

            self._client = Memory()
        except Exception:
            self._client = None

    def add_fact(self, user_id: str, fact: str) -> None:
        if self._client is None:
            return
        try:
            self._client.add([{"role": "user", "content": fact}], user_id=user_id)
        except Exception:
            return

    def list_facts(self, user_id: str | None = None) -> list[str]:
        if self._client is None:
            return []
        try:
            memories = self._client.get_all(user_id=user_id) or []
            return [m.get("memory", "") for m in memories if isinstance(m, dict) and m.get("memory")]
        except Exception:
            return []

    def get_context(self, user_id: str) -> str:
        facts = self.list_facts(user_id)
        return ("关于该用户已知的偏好与背景：\n" + "\n".join(f"- {f}" for f in facts)) if facts else ""

    def search(self, query: str, user_id: str | None = None, top_k: int = 5) -> list[str]:
        if self._client is None:
            return []
        try:
            resp = self._client.search(query, user_id=user_id, limit=top_k) or {}
            return [m.get("memory", "") for m in (resp.get("results") or []) if isinstance(m, dict) and m.get("memory")]
        except Exception:
            return []


class HonchoBackend(MemoryBackend):
    """honcho 后端（需安装 honcho-ai 并配置）。未配置时优雅降级为空。"""

    def __init__(self):
        self._client = None
        try:
            from honcho import Honcho  # type: ignore

            self._client = Honcho()
        except Exception:
            self._client = None

    def add_fact(self, user_id: str, fact: str) -> None:
        if self._client is None:
            return
        try:
            # honcho 以用户消息方式入库，供后续检索
            self._client.apps.users.messages.create(app_id=user_id or "teymer", user_id=user_id, content=fact)
        except Exception:
            return

    def list_facts(self, user_id: str | None = None) -> list[str]:
        return []

    def get_context(self, user_id: str) -> str:
        return ""

    def search(self, query: str, user_id: str | None = None, top_k: int = 5) -> list[str]:
        if self._client is None:
            return []
        try:
            resp = self._client.apps.users.sessions.search(app_id=user_id or "teymer", user_id=user_id, query=query, top_k=top_k)
            return [str(r) for r in (resp or [])][:top_k]
        except Exception:
            return []
