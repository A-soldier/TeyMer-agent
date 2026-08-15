"""测试用假模型：支持 bind_tools，可脚本化返回消息（含工具调用）。"""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import Field, PrivateAttr


def tool_call_ai(name: str, args: dict, call_id: str = "call_1") -> AIMessage:
    """构造一个带工具调用的 AIMessage。"""
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": call_id, "type": "tool_call"}])


class EchoChatModel(BaseChatModel):
    """始终返回固定文案的假模型，支持 bind_tools（忽略工具）。"""

    content: str = "你好！"

    @property
    def _llm_type(self) -> str:
        return "echo-fake"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=self.content))])

    def bind_tools(self, tools, *, tool_choice=None, **kwargs):
        return self


class ScriptedChatModel(BaseChatModel):
    """按脚本循环返回消息，可模拟「先调工具、再给最终答复」。"""

    messages: list = Field(default_factory=list)
    _idx: int = PrivateAttr(default=0)

    @property
    def _llm_type(self) -> str:
        return "scripted-fake"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        msg = self.messages[min(self._idx, len(self.messages) - 1)]
        self._idx += 1
        return ChatResult(generations=[ChatGeneration(message=msg)])

    def bind_tools(self, tools, *, tool_choice=None, **kwargs):
        return self
