"""TerminalResponseMiddleware —— 兜底空回复，避免静默结束。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage

from teymer.agent.state import ThreadState


class TerminalResponseMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def awrap_model_call(self, request, handler):
        resp = await handler(request)
        if isinstance(resp, AIMessage) and not resp.content:
            return AIMessage(content="（模型未返回有效回复）")
        return resp
