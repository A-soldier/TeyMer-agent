"""应用层依赖（单例客户端等）。"""

from __future__ import annotations

from teymer.client import TeyMerClient
from teymer.memory.manager import get_memory_manager
from teymer.persistence import get_thread_store

_client: TeyMerClient | None = None


def get_client() -> TeyMerClient:
    global _client
    if _client is None:
        _client = TeyMerClient()
    return _client


__all__ = ["get_client", "get_thread_store", "get_memory_manager"]
