"""TitleMiddleware —— 首轮交换后自动生成会话标题。"""

from __future__ import annotations

import logging

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from teymer.agent.state import ThreadState
from teymer.config.app_config import AppConfig, get_app_config

logger = logging.getLogger(__name__)


class TitleMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, app_config: AppConfig | None = None):
        self.app_config = app_config or get_app_config()

    async def aafter_agent(self, state, runtime):
        if state.get("title") or not (self.app_config.title.enabled):
            return None
        messages = state.get("messages") or []
        if len(messages) < 2:
            return None
        try:
            from teymer.models import create_chat_model

            user = next((m.content for m in messages if isinstance(m, HumanMessage)), "")
            ai = next((m.content for m in messages if isinstance(m, AIMessage)), "")
            model = create_chat_model(name=self.app_config.title.model, app_config=self.app_config)
            resp = await model.ainvoke(
                [SystemMessage(content="为对话生成一个不超过 12 个字的标题，只输出标题本身。"), HumanMessage(content=f"用户：{user}\n助手：{ai}")]
            )
            title = str(resp.content).strip().strip("\"'")[:50]
            # 同步到会话列表存储
            ctx = runtime.context or {}
            thread_id = ctx.get("thread_id") if isinstance(ctx, dict) else None
            if thread_id:
                from teymer.persistence import get_thread_store

                get_thread_store(self.app_config).upsert(thread_id, title=title)
            return {"title": title}
        except Exception:
            logger.warning("标题生成失败", exc_info=True)
            return None
