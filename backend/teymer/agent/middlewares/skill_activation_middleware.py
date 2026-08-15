"""SkillActivationMiddleware —— 用户以 /技能名 开头时，注入完整 SKILL.md。"""

from __future__ import annotations

import re

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import HumanMessage, SystemMessage

from teymer.agent.state import ThreadState
from teymer.skills.catalog import find_skill
from teymer.skills.types import Skill

_SLASH_RE = re.compile(r"^/([a-z0-9-]+)")


class SkillActivationMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, skills: list[Skill]):
        self.skills = skills

    async def awrap_model_call(self, request, handler):
        text = self._last_user_text(request.messages)
        name = self._match_slash(text)
        if name is None:
            return await handler(request)
        skill = find_skill(name, self.skills)
        if skill is None:
            return await handler(request)
        injection = SystemMessage(content=f"已激活技能 [{skill.name}]，请严格遵循以下技能说明：\n\n{skill.content()}")
        return await handler(request.override(messages=[injection, *request.messages]))

    @staticmethod
    def _last_user_text(messages) -> str:
        for m in reversed(messages):
            if isinstance(m, HumanMessage):
                return str(m.content)
        return ""

    @staticmethod
    def _match_slash(text: str) -> str | None:
        m = _SLASH_RE.match(text.strip())
        return m.group(1) if m else None
