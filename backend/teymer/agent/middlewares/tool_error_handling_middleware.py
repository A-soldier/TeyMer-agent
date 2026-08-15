"""ToolErrorHandlingMiddleware —— 工具异常转为 ToolMessage，运行不中断。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

from teymer.agent.state import ThreadState


class ToolErrorHandlingMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def awrap_tool_call(self, request, handler):
        try:
            return await handler(request)
        except Exception as exc:  # noqa: BLE001 - 转为 ToolMessage 反馈给模型
            tool_call = request.tool_call or {}
            return ToolMessage(
                content=f"工具执行失败：{type(exc).__name__}: {exc}",
                tool_call_id=tool_call.get("id", ""),
            )
