"""子智能体委派测试（后台并行）。"""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

import teymer.subagents.executor as executor_mod
from teymer.subagents.config import get_available_subagent_names, get_subagent_config
from teymer.subagents.executor import SubagentExecutor


class EchoFakeChatModel(BaseChatModel):
    @property
    def _llm_type(self) -> str:
        return "echo-fake"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content="子任务完成"))])

    def bind_tools(self, tools, *, tool_choice=None, **kwargs):
        return self


def _parent_state():
    return {"sandbox": {"sandbox_id": "t1"}, "thread_data": {"workspace_path": "/mnt/user-data/workspace"}}


def test_subagent_types():
    assert get_available_subagent_names() == ["general-purpose", "bash"]
    for name in ("general-purpose", "bash"):
        cfg = get_subagent_config(name)
        assert cfg is not None
        assert "task_tool" in cfg.disallowed_tools


async def test_subagent_execute_sync(monkeypatch, teymer_env):
    monkeypatch.setattr(executor_mod, "create_chat_model", lambda **kw: EchoFakeChatModel())
    executor = SubagentExecutor(get_subagent_config("general-purpose"))
    result = await executor.execute("做点事", parent_state=_parent_state(), thread_id="t1")
    assert result.status == "completed"
    assert result.output == "子任务完成"


async def test_subagent_background_parallel(monkeypatch, teymer_env):
    monkeypatch.setattr(executor_mod, "create_chat_model", lambda **kw: EchoFakeChatModel())
    executor = SubagentExecutor(get_subagent_config("general-purpose"))
    ids = [executor.execute_async(f"任务{i}", parent_state=_parent_state(), thread_id="t1") for i in range(2)]
    results = [await executor.await_result(i) for i in ids]
    assert all(r.status == "completed" for r in results)
    assert all(r.output == "子任务完成" for r in results)
