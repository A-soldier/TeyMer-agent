"""L1 离线集成测试：会调工具的假模型走完整链路。"""

from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

import teymer.agent.factory as factory_mod
from tests.fakes import ScriptedChatModel, tool_call_ai


def _config(thread_id: str = "t1"):
    return {"configurable": {"thread_id": thread_id}}


async def _run(monkeypatch, messages, thread_id="t1"):
    monkeypatch.setattr(factory_mod, "create_chat_model", lambda **kw: ScriptedChatModel(messages=messages))
    agent = factory_mod.make_agent(_config(thread_id))
    return await agent.ainvoke(
        {"messages": [HumanMessage("hi")]},
        config=_config(thread_id),
        context={"thread_id": thread_id},
    )


async def test_tool_call_full_loop(monkeypatch, teymer_env):
    result = await _run(
        monkeypatch,
        [tool_call_ai("bash_tool", {"command": "echo hello-from-sandbox"}), AIMessage(content="已执行")],
    )
    msgs = result["messages"]
    assert msgs[-1].content == "已执行"
    tool_contents = [str(m.content) for m in msgs if isinstance(m, ToolMessage)]
    assert any("hello-from-sandbox" in c for c in tool_contents)


async def test_write_then_read(monkeypatch, teymer_env):
    result = await _run(
        monkeypatch,
        [
            tool_call_ai("write_file_tool", {"path": "/mnt/user-data/workspace/a.txt", "content": "hello world"}, "c1"),
            tool_call_ai("read_file_tool", {"path": "/mnt/user-data/workspace/a.txt"}, "c2"),
            AIMessage(content="读到了"),
        ],
    )
    tool_contents = [str(m.content) for m in result["messages"] if isinstance(m, ToolMessage)]
    assert any("hello world" in c for c in tool_contents)


async def test_tool_exception_becomes_tool_message(monkeypatch, teymer_env):
    result = await _run(
        monkeypatch,
        [tool_call_ai("str_replace_tool", {"path": "/mnt/user-data/workspace/nope.txt", "old_str": "x", "new_str": "y"}), AIMessage(content="已处理")],
    )
    assert result["messages"][-1].content == "已处理"
    tool_contents = [str(m.content) for m in result["messages"] if isinstance(m, ToolMessage)]
    assert any("失败" in c or "Error" in c or "error" in c for c in tool_contents)


async def test_clarification_interrupts(monkeypatch, teymer_env):
    result = await _run(
        monkeypatch,
        [
            tool_call_ai("ask_clarification_tool", {"question": "要哪个方案？", "options": ["A", "B"]}),
            AIMessage(content="请问你要选哪个方案？"),
        ],
    )
    tool_contents = [str(m.content) for m in result["messages"] if isinstance(m, ToolMessage)]
    assert any("需要用户澄清" in c and "要哪个方案" in c for c in tool_contents)
    assert result["messages"][-1].content == "请问你要选哪个方案？"


async def test_multiturn_persistence(monkeypatch, teymer_env):
    monkeypatch.setattr(factory_mod, "create_chat_model", lambda **kw: ScriptedChatModel(messages=[AIMessage(content="第一轮回复"), AIMessage(content="第二轮回复")]))
    agent = factory_mod.make_agent(_config("mt"))
    r1 = await agent.ainvoke({"messages": [HumanMessage("第一问")]}, config=_config("mt"), context={"thread_id": "mt"})
    r2 = await agent.ainvoke({"messages": [HumanMessage("第二问")]}, config=_config("mt"), context={"thread_id": "mt"})
    contents = [str(m.content) for m in r2["messages"]]
    # 第二轮的状态应保留第一轮的历史
    assert "第一问" in contents and "第一轮回复" in contents
    assert "第二问" in contents and "第二轮回复" in contents


async def test_checkpoint_channel_values_serialize(monkeypatch, teymer_env):
    # 回归测试：aget 返回 dict（含 channel_values 键），历史接口要能正确序列化
    monkeypatch.setattr(factory_mod, "create_chat_model", lambda **kw: ScriptedChatModel(messages=[AIMessage(content="你好")]))
    agent = factory_mod.make_agent(_config("cv"))
    await agent.ainvoke({"messages": [HumanMessage("hi")]}, config=_config("cv"), context={"thread_id": "cv"})
    from teymer.runtime.checkpointer import get_checkpointer
    from teymer.runtime.worker import serialize_state

    cp = await get_checkpointer().aget({"configurable": {"thread_id": "cv"}})
    out = serialize_state(cp.get("channel_values") or {})
    types = [m["type"] for m in out["messages"]]
    assert "human" in types and "ai" in types


def test_run_stream_sse(monkeypatch, teymer_env):
    monkeypatch.setenv("TEYMER_AUTH_DISABLED", "1")
    monkeypatch.setattr(factory_mod, "create_chat_model", lambda **kw: ScriptedChatModel(messages=[AIMessage(content="你好")]))
    from fastapi.testclient import TestClient

    from gateway.app import app

    client = TestClient(app)
    with client.stream("POST", "/api/runs/stream", json={"input": "hi", "thread_id": "t1"}) as resp:
        body = "".join(resp.iter_text())
    assert "event: values" in body
    assert "event: end" in body
