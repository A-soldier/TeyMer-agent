"""DanglingToolCallMiddleware —— 补齐缺失 ToolMessage，避免模型历史出现悬空工具调用。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage, ToolMessage

from teymer.agent.state import ThreadState


class DanglingToolCallMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def abefore_model(self, state, runtime):
        messages = list(state.get("messages") or [])
        tool_msg_ids = {m.tool_call_id for m in messages if isinstance(m, ToolMessage) and getattr(m, "tool_call_id", None)}
        fixes: list[ToolMessage] = []
        for m in messages:
            if not isinstance(m, AIMessage):
                continue
            for tc in m.tool_calls or []:
                if tc.get("id") and tc["id"] not in tool_msg_ids:
                    fixes.append(ToolMessage(content="(此工具调用未完成，已忽略)", tool_call_id=tc["id"]))
                    tool_msg_ids.add(tc["id"])
        if fixes:
            return {"messages": fixes}
        return None
