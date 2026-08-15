"""DynamicContextMiddleware —— 把当前日期与用户记忆注入首条 HumanMessage。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import HumanMessage

from teymer.agent.state import ThreadState
from teymer.config.app_config import AppConfig, get_app_config
from teymer.memory.manager import get_memory_manager


class DynamicContextMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, app_config: AppConfig | None = None):
        self.app_config = app_config or get_app_config()

    async def awrap_model_call(self, request, handler):
        ctx = request.runtime.context or {}
        user_id = ctx.get("user_id", "default") if isinstance(ctx, dict) else "default"
        memory = get_memory_manager(self.app_config).get_context(user_id)
        if not memory:
            return await handler(request)
        reminder = f"<system-reminder>\n{memory}\n</system-reminder>"
        messages = list(request.messages)
        for i, m in enumerate(messages):
            if isinstance(m, HumanMessage):
                messages[i] = HumanMessage(content=f"{m.content}\n\n{reminder}")
                break
        return await handler(request.override(messages=messages))
