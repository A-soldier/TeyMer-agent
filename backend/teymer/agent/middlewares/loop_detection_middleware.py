"""LoopDetectionMiddleware —— 检测并打断重复的工具调用循环。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage

from teymer.agent.state import ThreadState


class LoopDetectionMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, max_repeated: int = 3):
        self.max_repeated = max_repeated

    @staticmethod
    def _key(tool_calls) -> tuple:
        return tuple((tc.get("name"), tc.get("args")) for tc in tool_calls)

    async def abefore_model(self, state, runtime):
        messages = [m for m in (state.get("messages") or []) if isinstance(m, AIMessage) and getattr(m, "tool_calls", None)]
        if len(messages) < self.max_repeated:
            return None
        last = self._key(messages[-1].tool_calls)
        count = 0
        for m in reversed(messages):
            if self._key(m.tool_calls) == last:
                count += 1
            else:
                break
        if count >= self.max_repeated:
            return {"messages": [AIMessage(content="检测到重复的工具调用，已打断循环。请直接基于已有信息给出结论。")]}
        return None
