"""各子系统配置模型——每个对应一个独立 config 模块，此处合并精简。"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ToolConfig(BaseModel):
    """工具注册项。``use`` 为工具类/函数路径。"""

    model_config = ConfigDict(extra="allow")

    name: str
    use: str
    group: str = "general"
    enabled: bool = True


class ToolGroupConfig(BaseModel):
    """工具分组，用于按组启用/限制工具。"""

    model_config = ConfigDict(extra="allow")

    name: str
    description: str = ""
    tools: list[str] = Field(default_factory=list)


class SandboxConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    use: str = "teymer.sandbox.local.local_sandbox_provider:LocalSandboxProvider"
    workspace_dir: str | None = None
    allow_bash: bool = True


class SkillsConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    path: str = "skills"
    container_path: str = "/mnt/skills"
    deferred_discovery: bool = False  # 简化版默认关闭（内联技能元数据）


class MemoryConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    mode: str = "middleware"  # middleware | tool
    backend: str = "sqlite"  # 单一后端
    max_facts: int = 200


class SummarizationConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    trigger_tokens: int = 50_000
    trigger_messages: int = 30
    keep_recent: int = 10
    model: str | None = None


class TitleConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    model: str | None = None


class TokenUsageConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True


class UploadsConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    max_file_size_mb: int = 50


class DatabaseConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    backend: str = "sqlite"
    sqlite_path: str = ".teymer/state.db"
    checkpoint_path: str = ".teymer/checkpoint.db"


class SchedulerConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = False
    poll_interval_seconds: int = 15


class ChannelsConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    langgraph_url: str = "http://localhost:8001/api"
    gateway_url: str = "http://localhost:8001"
    telegram: "TelegramChannelConfig | None" = None


class TelegramChannelConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = False
    bot_token: str | None = None
    allowed_users: list[str] = Field(default_factory=list)


class AuthConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    jwt_secret: str | None = None


class McpConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    servers: dict[str, dict] = Field(default_factory=dict)


class LoopDetectionConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = True
    max_repeated_tool_calls: int = 3


class TokenBudgetConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = False
    warn_tokens: int = 50_000
    hard_limit_tokens: int = 100_000


class ReadBeforeWriteConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = False


class SubagentsConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    enabled: bool = False
    max_concurrent: int = 3
    max_total: int = 10


ChannelsConfig.model_rebuild()
