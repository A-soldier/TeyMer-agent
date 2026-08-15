"""SubagentLimitMiddleware —— 限制每次运行委派的子智能体数量。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

from teymer.agent.state import ThreadState


class SubagentLimitMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, max_total: int = 10):
        self.max_total = max_total
        self._count = 0

    async def awrap_tool_call(self, request, handler):
        tool_call = request.tool_call or {}
        if tool_call.get("name") != "task_tool":
            return await handler(request)
        if self._count >= self.max_total:
            return ToolMessage(content=f"已达到子智能体数量上限（{self.max_total}），请直接自行完成剩余工作", tool_call_id=tool_call.get("id", ""))
        self._count += 1
        return await handler(request)
