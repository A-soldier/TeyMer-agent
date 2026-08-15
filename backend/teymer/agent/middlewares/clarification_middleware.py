"""ClarificationMiddleware —— 拦截 ask_clarification，把问题标记给用户。

当前为「软澄清」：工具返回带标记的 ToolMessage，模型随后把问题作为最终答复呈现给用户。
硬中断（暂停运行、下一条用户消息作为 resume 输入）需要 run worker 支持 ``interrupt()``，
留作后续增强。
"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

from teymer.agent.state import ThreadState


class ClarificationMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def awrap_tool_call(self, request, handler):
        tool_call = request.tool_call or {}
        if tool_call.get("name") != "ask_clarification_tool":
            return await handler(request)
        args = tool_call.get("args") or {}
        question = args.get("question", "")
        options = args.get("options")
        content = f"[需要用户澄清] {question}"
        if options:
            content += "\n选项：" + "、".join(str(o) for o in options)
        return ToolMessage(content=content, tool_call_id=tool_call.get("id", ""))
