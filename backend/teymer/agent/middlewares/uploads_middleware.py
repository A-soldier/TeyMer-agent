"""UploadsMiddleware —— 把会话上传文件列表注入上下文。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import HumanMessage

from teymer.agent.state import ThreadState


class UploadsMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def awrap_model_call(self, request, handler):
        files = (request.state or {}).get("uploaded_files") or []
        if not files:
            return await handler(request)
        names = [f.get("name") if isinstance(f, dict) else str(f) for f in files]
        reminder = "<system-reminder>用户已上传文件：" + "、".join(names) + "（在 /mnt/user-data/uploads 下）</system-reminder>"
        messages = list(request.messages)
        for i, m in enumerate(messages):
            if isinstance(m, HumanMessage):
                messages[i] = HumanMessage(content=f"{m.content}\n\n{reminder}")
                break
        return await handler(request.override(messages=messages))
