"""TokenUsageMiddleware —— 累计每轮 token 用量到 state.token_usage。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage

from teymer.agent.state import ThreadState


class TokenUsageMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def aafter_model(self, state, runtime):
        messages = state.get("messages") or []
        last = messages[-1] if messages else None
        if not isinstance(last, AIMessage):
            return None
        usage = getattr(last, "usage_metadata", None) or {}
        if not usage:
            return None
        return {
            "token_usage": {
                "input": usage.get("input_tokens", 0),
                "output": usage.get("output_tokens", 0),
                "total": usage.get("total_tokens", 0),
            }
        }
