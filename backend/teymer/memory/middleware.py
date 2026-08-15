"""MemoryMiddleware —— 被动抽取：每轮结束后提取并写入长期记忆。"""

from __future__ import annotations

import logging

from langchain.agents.middleware import AgentMiddleware

from teymer.agent.state import ThreadState
from teymer.config.app_config import AppConfig, get_app_config
from teymer.memory.extraction import extract_memory_facts
from teymer.memory.manager import get_memory_manager

logger = logging.getLogger(__name__)


class MemoryMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, app_config: AppConfig | None = None):
        self.app_config = app_config

    async def aafter_agent(self, state, runtime):
        config = self.app_config or get_app_config()
        if not config.memory.enabled or config.memory.mode != "middleware":
            return None
        messages = state.get("messages") or []
        if not messages:
            return None
        ctx = runtime.context or {}
        user_id = ctx.get("user_id", "default") if isinstance(ctx, dict) else "default"
        try:
            facts = await extract_memory_facts(messages, app_config=config)
            manager = get_memory_manager(config)
            for fact in facts:
                manager.add_fact(user_id, fact)
        except Exception:
            logger.exception("记忆抽取失败")
        return None
