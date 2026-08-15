"""TodoMiddleware —— 计划模式：注入 write_todos 工具与任务管理提示。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.types import Command

from teymer.agent.state import ThreadState
from teymer.tools.types import Runtime

_TODO_PROMPT = (
    "对于需要 3 步以上的复杂任务，请用 write_todos 工具维护任务清单："
    "开始时标记 in_progress，完成后立即标记 completed，保持至少一个 in_progress。简单任务不要用。"
)


@tool
async def write_todos_tool(todos: list[dict], *, runtime: Runtime) -> Command:
    """创建或更新任务清单。每个任务含 {id, content, status}，status 取值 pending/in_progress/completed。"""
    return Command(
        update={
            "todos": todos,
            "messages": [ToolMessage(content=f"已更新任务清单（{len(todos)} 项）", tool_call_id=runtime.tool_call_id)],
        }
    )


class TodoMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self):
        self.tools = [write_todos_tool]

    async def awrap_model_call(self, request, handler):
        sm = request.system_message
        if sm is not None:
            new_sm = SystemMessage(content=(str(sm.content) + "\n\n" + _TODO_PROMPT) if sm.content else _TODO_PROMPT)
            return await handler(request.override(system_message=new_sm))
        return await handler(request)
