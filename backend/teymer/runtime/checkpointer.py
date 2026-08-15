"""会话 checkpointer —— 跨轮次持久化会话状态（含消息历史）。"""

from __future__ import annotations

from langgraph.checkpoint.memory import InMemorySaver

_saver: InMemorySaver | None = None


def get_checkpointer() -> InMemorySaver:
    global _saver
    if _saver is None:
        _saver = InMemorySaver()
    return _saver


def reset_checkpointer() -> None:
    """测试用：清空会话状态。"""
    global _saver
    _saver = None
