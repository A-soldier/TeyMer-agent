"""模型工厂 。

按 ``ModelConfig.use`` 解析 provider 类，剥离框架元数据键后透传构造，
再应用思考开关与采样覆盖。
"""

from __future__ import annotations

import logging
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from teymer.config.app_config import AppConfig, get_app_config
from teymer.config.model_config import ModelConfig
from teymer.utils.reflection import resolve_class

logger = logging.getLogger(__name__)

# 框架元数据键：不传给 provider 构造函数
_FRAMEWORK_KEYS = {
    "name",
    "display_name",
    "use",
    "supports_thinking",
    "supports_reasoning_effort",
    "supports_vision",
    "context_window",
    "when_thinking_enabled",
    "when_thinking_disabled",
    "stream_chunk_timeout",
    "use_responses_api",
    "output_version",
}


def _build_kwargs(mc: ModelConfig, overrides: dict[str, Any] | None) -> dict[str, Any]:
    kwargs = mc.model_dump(exclude_none=True)
    for key in _FRAMEWORK_KEYS:
        kwargs.pop(key, None)
    # 兼容 api_base -> base_url
    if "api_base" in kwargs:
        kwargs.setdefault("base_url", kwargs.pop("api_base"))
    if overrides:
        kwargs.update(overrides)
    kwargs.setdefault("streaming", True)
    return kwargs


def create_chat_model(
    name: str | None = None,
    thinking_enabled: bool = False,
    *,
    reasoning_effort: str | None = None,
    app_config: AppConfig | None = None,
    model_overrides: dict[str, Any] | None = None,
) -> BaseChatModel:
    config = app_config or get_app_config()
    model_name = name or config.default_model_name()
    if model_name is None:
        raise ValueError("未配置任何模型。请在 config.yaml 的 models 中至少配置一个。")
    mc = config.get_model_config(model_name)
    if mc is None:
        raise ValueError(f"模型 '{model_name}' 未在配置中找到。")

    kwargs = _build_kwargs(mc, model_overrides)

    if mc.supports_thinking:
        if thinking_enabled:
            kwargs.update(mc.when_thinking_enabled)
            if reasoning_effort and mc.supports_reasoning_effort:
                kwargs["reasoning_effort"] = reasoning_effort
        else:
            kwargs.update(mc.when_thinking_disabled)

    cls = resolve_class(mc.use, BaseChatModel)
    return cls(**kwargs)
