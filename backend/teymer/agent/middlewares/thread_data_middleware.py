"""ThreadDataMiddleware —— 注入会话虚拟路径（workspace/uploads/outputs）。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware

from teymer.agent.state import ThreadState


class ThreadDataMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def abefore_agent(self, state, runtime):
        return {
            "thread_data": {
                "workspace_path": "/mnt/user-data/workspace",
                "uploads_path": "/mnt/user-data/uploads",
                "outputs_path": "/mnt/user-data/outputs",
            }
        }
