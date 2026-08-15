"""反射工具测试。"""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

from teymer.utils.reflection import resolve_class, resolve_variable


def test_resolve_variable_colon():
    cls = resolve_variable("langchain_openai:ChatOpenAI")
    assert cls is ChatOpenAI


def test_resolve_class():
    cls = resolve_class("langchain_openai:ChatOpenAI", BaseChatModel)
    assert issubclass(cls, BaseChatModel)
