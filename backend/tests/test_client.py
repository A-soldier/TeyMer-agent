"""内嵌客户端测试。"""

from __future__ import annotations

from langchain_core.messages import AIMessage

import teymer.runtime.worker as worker_mod
from teymer.client import TeyMerClient


def test_list_models_and_skills(teymer_env):
    client = TeyMerClient()
    assert client.list_models()["models"][0]["name"] == "test-model"
    assert client.list_skills()["skills"] == []  # cwd 无 skills 目录


def test_goal_management(teymer_env):
    client = TeyMerClient()
    client.set_goal("t1", "完成实现")
    assert client.get_goal("t1")["goal"]["condition"] == "完成实现"
    client.clear_goal("t1")
    assert client.get_goal("t1")["goal"] is None


class _FakeAgent:
    async def astream(self, input, config=None, context=None, stream_mode=None):
        yield {"messages": [AIMessage(content="你好")]}


async def test_client_achat(monkeypatch, teymer_env):
    monkeypatch.setattr(worker_mod, "make_agent", lambda config: _FakeAgent())
    client = TeyMerClient()
    reply = await client.achat("hi", thread_id="t1")
    assert reply == "你好"
