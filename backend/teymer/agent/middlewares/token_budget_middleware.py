"""TokenBudgetMiddleware —— 强制单次运行的 token 硬上限。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware

from teymer.agent.state import ThreadState


class TokenBudgetMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, hard_limit_tokens: int = 100_000):
        self.hard_limit = hard_limit_tokens

    async def abefore_model(self, state, runtime):
        usage = state.get("token_usage") or {}
        if usage.get("total", 0) >= self.hard_limit:
            raise RuntimeError(f"已超出 token 预算上限（{self.hard_limit}）")
        return None
