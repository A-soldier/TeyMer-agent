"""模型工厂测试。"""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

from teymer.config.app_config import get_app_config
from teymer.models.factory import _build_kwargs, create_chat_model


def test_create_chat_model_returns_model(teymer_env):
    cfg = get_app_config()
    model = create_chat_model(name="test-model", app_config=cfg)
    assert isinstance(model, BaseChatModel)
    assert isinstance(model, ChatOpenAI)


def test_build_kwargs_excludes_framework_keys(teymer_env):
    mc = get_app_config().get_model_config("test-model")
    kwargs = _build_kwargs(mc, None)
    for key in ("use", "name", "display_name", "supports_thinking", "context_window"):
        assert key not in kwargs
    assert kwargs["model"] == "gpt-4o-mini"


def test_create_chat_model_unknown_name_raises(teymer_env):
    import pytest

    with pytest.raises(ValueError):
        create_chat_model(name="nope", app_config=get_app_config())
