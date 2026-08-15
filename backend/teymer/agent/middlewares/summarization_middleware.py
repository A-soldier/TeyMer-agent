"""SummarizationMiddleware —— 上下文超限时把早期消息压缩成摘要。"""

from __future__ import annotations

import logging

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage, SystemMessage

from teymer.agent.state import ThreadState
from teymer.config.app_config import AppConfig, get_app_config

logger = logging.getLogger(__name__)


class SummarizationMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, app_config: AppConfig | None = None):
        self.app_config = app_config or get_app_config()

    async def abefore_model(self, state, runtime):
        cfg = self.app_config.summarization
        if not cfg.enabled:
            return None
        messages = state.get("messages") or []
        if len(messages) <= cfg.trigger_messages:
            return None
        old = messages[: -cfg.keep_recent]
        if not old:
            return None
        try:
            summary = await self._summarize(old)
        except Exception:
            logger.warning("摘要生成失败，跳过", exc_info=True)
            return None
        removes = [RemoveMessage(id=m.id) for m in old if getattr(m, "id", None)]
        return {"summary_text": summary, "messages": [*removes, AIMessage(content=f"（历史摘要）{summary}")]}

    async def _summarize(self, messages: list) -> str:
        from teymer.models import create_chat_model

        convo = "\n".join(f"{m.type}: {str(m.content)[:500]}" for m in messages[-20:])
        model = create_chat_model(name=self.app_config.summarization.model, app_config=self.app_config)
        resp = await model.ainvoke(
            [SystemMessage(content="把以下对话压缩成要点摘要，保留关键事实、用户偏好与结论。"), HumanMessage(content=convo)]
        )
        return str(resp.content).strip()
