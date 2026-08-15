"""子智能体执行器（后台并行版）。

``execute_async`` 在后台启动子智能体，多个 task_tool 调用（同一轮的并行工具调用）各自
后台运行，实现并行委派；``await_result`` 轮询结果，并携带 token/turn 上限与状态合约。
"""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import HumanMessage

from teymer.agent.middlewares.clarification_middleware import ClarificationMiddleware
from teymer.agent.middlewares.dangling_tool_call_middleware import DanglingToolCallMiddleware
from teymer.agent.middlewares.tool_error_handling_middleware import ToolErrorHandlingMiddleware
from teymer.agent.state import ThreadState
from teymer.config.app_config import AppConfig, get_app_config
from teymer.models import create_chat_model
from teymer.subagents.config import SubagentConfig
from teymer.subagents.status_contract import SubagentResult
from teymer.tools import get_available_tools


class SubagentExecutor:
    _background: dict[str, asyncio.Task] = {}

    def __init__(self, config: SubagentConfig, app_config: AppConfig | None = None):
        self.config = config
        self.app_config = app_config or get_app_config()

    def _filter_tools(self, tools: list) -> list:
        if self.config.tools is not None:
            tools = [t for t in tools if t.name in self.config.tools]
        return [t for t in tools if t.name not in self.config.disallowed_tools]

    def _middlewares(self) -> list[AgentMiddleware]:
        return [DanglingToolCallMiddleware(), ToolErrorHandlingMiddleware(), ClarificationMiddleware()]

    async def execute(self, task: str, *, parent_state: dict, thread_id: str, user_id: str | None = None) -> SubagentResult:
        return await self._run(task, parent_state=parent_state, thread_id=thread_id, user_id=user_id, task_id=uuid.uuid4().hex)

    def execute_async(self, task: str, *, parent_state: dict, thread_id: str, user_id: str | None = None) -> str:
        task_id = uuid.uuid4().hex
        self._background[task_id] = asyncio.create_task(
            self._run(task, parent_state=parent_state, thread_id=thread_id, user_id=user_id, task_id=task_id)
        )
        return task_id

    async def await_result(self, task_id: str, timeout: float | None = None) -> SubagentResult:
        bg = self._background.get(task_id)
        if bg is None:
            return SubagentResult(task_id=task_id, status="failed", output="子智能体任务不存在或已结束")
        try:
            return await asyncio.wait_for(bg, timeout=timeout)
        except asyncio.TimeoutError:
            return SubagentResult(task_id=task_id, status="timed_out", output="子智能体执行超时")
        except Exception as exc:  # noqa: BLE001
            return SubagentResult(task_id=task_id, status="failed", output=str(exc))
        finally:
            self._background.pop(task_id, None)

    def cancel(self, task_id: str) -> None:
        bg = self._background.get(task_id)
        if bg is not None:
            bg.cancel()

    async def _run(self, task: str, *, parent_state: dict, thread_id: str, user_id: str | None, task_id: str) -> SubagentResult:
        tools = self._filter_tools(get_available_tools(app_config=self.app_config))
        subagent = create_agent(
            model=create_chat_model(name=self.config.model, app_config=self.app_config),
            tools=tools,
            middleware=self._middlewares(),
            system_prompt=self.config.system_prompt,
            state_schema=ThreadState,
        )
        initial_state: dict[str, Any] = {
            "messages": [HumanMessage(task)],
            "sandbox": parent_state.get("sandbox"),
            "thread_data": parent_state.get("thread_data"),
        }
        config = {
            "configurable": {
                "thread_id": f"{thread_id}:{self.config.name}:{task_id}",
                "recursion_limit": self.config.max_turns,
            }
        }
        total_tokens = 0
        final_messages: list = []
        try:
            async for chunk in subagent.astream(
                initial_state,
                config=config,
                context={"thread_id": thread_id, "user_id": user_id},
                stream_mode="values",
            ):
                final_messages = chunk.get("messages") or []
                if final_messages:
                    last = final_messages[-1]
                    usage = getattr(last, "usage_metadata", None) or {}
                    total_tokens = usage.get("total_tokens", 0) or total_tokens
                    if self.config.max_tokens and total_tokens >= self.config.max_tokens:
                        return SubagentResult(task_id=task_id, status="completed", output=str(last.content), stop_reason="token_capped", token_usage={"total_tokens": total_tokens})
        except asyncio.CancelledError:
            return SubagentResult(task_id=task_id, status="cancelled", output="已取消")
        except Exception as exc:  # noqa: BLE001
            return SubagentResult(task_id=task_id, status="failed", output=str(exc))
        output = str(final_messages[-1].content) if final_messages else ""
        return SubagentResult(task_id=task_id, status="completed", output=output, token_usage={"total_tokens": total_tokens})
