"""SystemMessageCoalescingMiddleware —— 把多条 SystemMessage 合并为一条。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import SystemMessage

from teymer.agent.state import ThreadState


class SystemMessageCoalescingMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def awrap_model_call(self, request, handler):
        messages = list(request.messages)
        systems = [m for m in messages if isinstance(m, SystemMessage)]
        if len(systems) <= 1:
            return await handler(request)
        others = [m for m in messages if not isinstance(m, SystemMessage)]
        merged = SystemMessage(content="\n\n".join(str(s.content) for s in systems))
        return await handler(request.override(messages=[merged, *others]))
