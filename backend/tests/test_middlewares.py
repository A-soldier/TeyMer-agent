"""中间件测试。"""

from __future__ import annotations

from langchain_core.messages import AIMessage, ToolMessage

import pytest

from teymer.agent.factory import build_middlewares
from teymer.agent.middlewares.loop_detection_middleware import LoopDetectionMiddleware
from teymer.agent.middlewares.read_before_write_middleware import ReadBeforeWriteMiddleware
from teymer.agent.middlewares.subagent_limit_middleware import SubagentLimitMiddleware
from teymer.agent.middlewares.token_budget_middleware import TokenBudgetMiddleware
from teymer.config.app_config import AppConfig
from teymer.config.model_config import ModelConfig
from teymer.config.subsystems import LoopDetectionConfig, ReadBeforeWriteConfig, TokenBudgetConfig


def _full_config() -> AppConfig:
    return AppConfig(
        models=[ModelConfig(name="m", model="m", supports_vision=True)],
        token_budget=TokenBudgetConfig(enabled=True),
        read_before_write=ReadBeforeWriteConfig(enabled=True),
        loop_detection=LoopDetectionConfig(enabled=True),
    )


def test_middleware_count_is_20():
    cfg = _full_config()
    mw = build_middlewares(
        {"configurable": {"is_plan_mode": True, "subagent_enabled": True}},
        cfg,
        [],
        model_name="m",
    )
    assert len(mw) == 20


class _Req:
    def __init__(self, name, args):
        self.tool_call = {"name": name, "args": args, "id": "id1"}


async def _handler(req):
    return "ok"


async def test_read_before_write_blocks_write():
    mw = ReadBeforeWriteMiddleware(enabled=True)
    result = await mw.awrap_tool_call(_Req("write_file_tool", {"path": "/a.txt"}), _handler)
    assert isinstance(result, ToolMessage) and "read_file" in result.content


async def test_read_before_write_allows_after_read():
    mw = ReadBeforeWriteMiddleware(enabled=True)
    await mw.awrap_tool_call(_Req("read_file_tool", {"path": "/a.txt"}), _handler)
    result = await mw.awrap_tool_call(_Req("write_file_tool", {"path": "/a.txt"}), _handler)
    assert result == "ok"


async def test_subagent_limit():
    mw = SubagentLimitMiddleware(max_total=1)
    assert await mw.awrap_tool_call(_Req("task_tool", {"description": "x"}), _handler) == "ok"
    result = await mw.awrap_tool_call(_Req("task_tool", {"description": "y"}), _handler)
    assert isinstance(result, ToolMessage) and "上限" in result.content


async def test_loop_detection():
    mw = LoopDetectionMiddleware(max_repeated=2)
    msgs = [
        AIMessage(content="", tool_calls=[{"name": "bash_tool", "args": {"command": "ls"}, "id": "1", "type": "tool_call"}]),
        AIMessage(content="", tool_calls=[{"name": "bash_tool", "args": {"command": "ls"}, "id": "2", "type": "tool_call"}]),
    ]
    update = await mw.abefore_model({"messages": msgs}, None)
    assert update is not None and "循环" in update["messages"][0].content


async def test_token_budget():
    mw = TokenBudgetMiddleware(hard_limit_tokens=100)
    with pytest.raises(RuntimeError):
        await mw.abefore_model({"token_usage": {"total": 100}}, None)
    assert await mw.abefore_model({"token_usage": {"total": 50}}, None) is None
