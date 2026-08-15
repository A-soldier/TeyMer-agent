"""SandboxMiddleware —— 沙箱生命周期管理（before_agent 获取 / after_agent 释放）。

thread_id / user_id 从 ``runtime.context`` 读取（由运行层注入到 config["context"]）。
"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware

from teymer.agent.state import ThreadState
from teymer.sandbox.sandbox_provider import get_sandbox_provider


def _context(runtime) -> dict:
    return (runtime.context or {}) if isinstance(runtime.context, dict) else {}


class SandboxMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def abefore_agent(self, state, runtime):
        ctx = _context(runtime)
        provider = get_sandbox_provider()
        sid = provider.acquire(ctx.get("thread_id", "default"), user_id=ctx.get("user_id"))
        return {"sandbox": {"sandbox_id": sid}}

    async def aafter_agent(self, state, runtime):
        sandbox = (state or {}).get("sandbox") or {}
        sid = sandbox.get("sandbox_id") if isinstance(sandbox, dict) else None
        if sid:
            get_sandbox_provider().release(sid)
        return None
