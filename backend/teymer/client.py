"""内嵌客户端 TeyMerClient —— 无需 HTTP 服务即可进程内使用智能体。"""

from __future__ import annotations

import asyncio
import uuid
from pathlib import Path
from typing import Any, AsyncIterator

from langchain_core.messages import HumanMessage

from teymer.config.app_config import AppConfig, get_app_config
from teymer.runtime import RunManager, StreamBridge, StreamEvent, run_agent
from teymer.sandbox.sandbox_provider import get_sandbox_provider
from teymer.skills.catalog import get_enabled_skills


class TeyMerClient:
    def __init__(self, app_config: AppConfig | None = None):
        self.app_config = app_config or get_app_config()
        self.bridge = StreamBridge()
        self.run_manager = RunManager()
        self._goals: dict[str, str] = {}

    # —— 对话 ——
    async def stream(
        self,
        message: str,
        thread_id: str = "default",
        user_id: str | None = None,
        **run_opts: Any,
    ) -> AsyncIterator[StreamEvent]:
        run_id = uuid.uuid4().hex
        record = self.run_manager.create(run_id, thread_id)
        task = asyncio.create_task(
            run_agent(
                self.bridge,
                self.run_manager,
                record,
                thread_id=thread_id,
                user_id=user_id,
                messages=[HumanMessage(message)],
                app_config=self.app_config,
                **run_opts,
            )
        )
        async for evt in self.bridge.subscribe(run_id):
            yield evt
        await task

    async def achat(self, message: str, thread_id: str = "default", **run_opts: Any) -> str:
        last_state = None
        async for evt in self.stream(message, thread_id, **run_opts):
            if evt.event == "values":
                last_state = evt.data
        if last_state is None:
            return ""
        messages = last_state.get("messages") or []
        return str(messages[-1]["content"]) if messages else ""

    def chat(self, message: str, thread_id: str = "default", **run_opts: Any) -> str:
        return asyncio.run(self.achat(message, thread_id, **run_opts))

    # —— 配置与管理 ——
    def list_models(self) -> dict:
        return {"models": [m.model_dump() for m in self.app_config.models]}

    def list_skills(self) -> dict:
        return {"skills": [{"name": s.name, "description": s.description} for s in get_enabled_skills(self.app_config)]}

    def set_goal(self, thread_id: str, condition: str) -> dict:
        self._goals[thread_id] = condition
        return {"goal": {"condition": condition}}

    def get_goal(self, thread_id: str) -> dict:
        return {"goal": {"condition": self._goals[thread_id]} if thread_id in self._goals else None}

    def clear_goal(self, thread_id: str) -> dict:
        self._goals.pop(thread_id, None)
        return {"goal": None}

    def upload_files(self, thread_id: str, paths: list[str | Path], user_id: str | None = None) -> dict:
        provider = get_sandbox_provider()
        sid = provider.acquire(thread_id, user_id=user_id)
        sandbox = provider.get(sid)
        if sandbox is None:
            return {"success": False, "files": []}
        files = []
        for p in paths:
            src = Path(p)
            sandbox.update_file(f"/mnt/user-data/uploads/{src.name}", src.read_bytes())
            files.append({"name": src.name})
        return {"success": True, "files": files}
