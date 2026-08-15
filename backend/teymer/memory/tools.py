"""记忆工具（显式 CRUD，供 tool 模式或按需检索）。"""

from __future__ import annotations

from langchain_core.tools import tool

from teymer.memory.manager import get_memory_manager
from teymer.tools.types import Runtime


def _user_id(runtime: Runtime) -> str:
    ctx = runtime.context or {}
    return ctx.get("user_id", "default") if isinstance(ctx, dict) else "default"


@tool
def memory_search_tool(query: str, *, runtime: Runtime) -> str:
    """检索长期记忆中与该查询相关的事实。"""
    hits = get_memory_manager().search(query, user_id=_user_id(runtime))
    return "\n".join(f"- {h}" for h in hits) if hits else "(无相关记忆)"


@tool
def memory_add_tool(fact: str, *, runtime: Runtime) -> str:
    """把一条稳定的用户级事实写入长期记忆。"""
    get_memory_manager().add_fact(_user_id(runtime), fact)
    return f"已记住：{fact}"


MEMORY_TOOLS = [memory_search_tool, memory_add_tool]
