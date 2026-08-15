"""模型配置（ModelConfig）。"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ModelConfig(BaseModel):
    """单个聊天模型的定义。

    ``use`` 为 provider 类路径（如 ``langchain_openai:ChatOpenAI``）；
    其余字段透传给 provider 构造函数。``extra="allow"`` 以便支持任意 provider 专属参数。
    """

    model_config = ConfigDict(extra="allow")

    name: str
    display_name: str = ""
    use: str = "langchain_openai:ChatOpenAI"
    model: str
    api_key: str | None = None
    base_url: str | None = None
    context_window: int = 128_000
    supports_thinking: bool = False
    supports_reasoning_effort: bool = False
    supports_vision: bool = False
    max_tokens: int | None = None
    temperature: float | None = None
    # 思考开关对应的 provider 专属 kwargs（透传）
    when_thinking_enabled: dict[str, Any] = Field(default_factory=dict)
    when_thinking_disabled: dict[str, Any] = Field(default_factory=dict)
    stream_chunk_timeout: float = 240.0
    use_responses_api: bool = False
    output_version: str | None = None
