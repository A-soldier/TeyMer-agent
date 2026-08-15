"""智能体工厂端到端测试（离线，用 EchoFakeChatModel）。"""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult

import teymer.agent.factory as factory_mod
from teymer.config.app_config import get_app_config


class EchoFakeChatModel(BaseChatModel):
    """始终返回固定文案的假模型，支持 bind_tools（忽略工具）。"""

    @property
    def _llm_type(self) -> str:
        return "echo-fake"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content="你好！"))])

    def bind_tools(self, tools, *, tool_choice=None, **kwargs):
        return self


def _config(thread_id: str = "t1"):
    return {"configurable": {"thread_id": thread_id}}


async def test_make_agent_invokes(monkeypatch, teymer_env):
    monkeypatch.setattr(factory_mod, "create_chat_model", lambda **kw: EchoFakeChatModel())
    agent = factory_mod.make_agent(_config())
    result = await agent.ainvoke({"messages": [HumanMessage("hi")]}, config=_config(), context={"thread_id": "t1"})
    messages = result.get("messages", [])
    assert messages and messages[-1].content == "你好！"
    # 沙箱已由 SandboxMiddleware 初始化
    assert result.get("sandbox", {}).get("sandbox_id") == "t1"
    assert result.get("thread_data", {}).get("workspace_path") == "/mnt/user-data/workspace"


async def test_make_agent_registers_sandbox_tools(monkeypatch, teymer_env):
    monkeypatch.setattr(factory_mod, "create_chat_model", lambda **kw: EchoFakeChatModel())
    factory_mod.make_agent(_config())
    # create_agent 返回的图包含工具节点；通过 tools 名称断言沙箱工具已注册
    from teymer.tools import get_available_tools

    names = {t.name for t in get_available_tools(app_config=get_app_config())}
    assert {"bash_tool", "read_file_tool", "write_file_tool", "str_replace_tool", "present_file_tool", "ask_clarification_tool"} <= names
