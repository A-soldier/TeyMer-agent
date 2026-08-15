"""task 工具 —— 后台并行委派子任务，轮询等待结果。"""

from __future__ import annotations

from langchain_core.tools import tool

from teymer.subagents.config import get_available_subagent_names, get_subagent_config
from teymer.subagents.executor import SubagentExecutor
from teymer.tools.types import Runtime


@tool
async def task_tool(description: str, subagent_type: str = "general-purpose", *, runtime: Runtime) -> str:
    """把一个独立的子任务委派给子智能体并行执行，并返回其结果。

    可同时委派多个相互独立的子任务以并行加速。subagent_type 取值：general-purpose（通用）、bash（命令/文件）。
    """
    config = get_subagent_config(subagent_type)
    if config is None:
        return f"错误：未知子智能体类型 {subagent_type!r}（可用：{', '.join(get_available_subagent_names())}）"
    state = runtime.state or {}
    ctx = runtime.context or {}
    thread_id = ctx.get("thread_id", "default") if isinstance(ctx, dict) else "default"
    user_id = ctx.get("user_id") if isinstance(ctx, dict) else None

    executor = SubagentExecutor(config)
    task_id = executor.execute_async(description, parent_state=state, thread_id=thread_id, user_id=user_id)
    result = await executor.await_result(task_id, timeout=config.timeout_seconds)

    if result.status == "completed":
        suffix = f"（{result.stop_reason}）" if result.stop_reason else ""
        return f"[子智能体 {config.name}] 完成{suffix}：\n{result.output}"
    return f"[子智能体 {config.name}] {result.status}：\n{result.output}"
