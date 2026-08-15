"""AppConfig —— 顶层配置聚合 + YAML 加载 + 热重载单例。

pydantic 聚合、``from_file`` 读取、env 变量展开、按 mtime 热重载单例。
"""

from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from teymer.config.model_config import ModelConfig
from teymer.config.subsystems import (
    AuthConfig,
    ChannelsConfig,
    DatabaseConfig,
    LoopDetectionConfig,
    McpConfig,
    MemoryConfig,
    ReadBeforeWriteConfig,
    SchedulerConfig,
    SandboxConfig,
    SkillsConfig,
    SubagentsConfig,
    SummarizationConfig,
    TitleConfig,
    TokenBudgetConfig,
    TokenUsageConfig,
    ToolConfig,
    ToolGroupConfig,
    UploadsConfig,
)


class AppConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    config_version: int = 1
    log_level: str = "info"

    models: list[ModelConfig] = Field(default_factory=list)
    tool_groups: list[ToolGroupConfig] = Field(default_factory=list)
    tools: list[ToolConfig] = Field(default_factory=list)

    sandbox: SandboxConfig = Field(default_factory=SandboxConfig)
    skills: SkillsConfig = Field(default_factory=SkillsConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    summarization: SummarizationConfig = Field(default_factory=SummarizationConfig)
    title: TitleConfig = Field(default_factory=TitleConfig)
    token_usage: TokenUsageConfig = Field(default_factory=TokenUsageConfig)
    uploads: UploadsConfig = Field(default_factory=UploadsConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    scheduler: SchedulerConfig = Field(default_factory=SchedulerConfig)
    channels: ChannelsConfig = Field(default_factory=ChannelsConfig)
    auth: AuthConfig = Field(default_factory=AuthConfig)
    mcp: McpConfig = Field(default_factory=McpConfig)

    loop_detection: LoopDetectionConfig = Field(default_factory=LoopDetectionConfig)
    token_budget: TokenBudgetConfig = Field(default_factory=TokenBudgetConfig)
    read_before_write: ReadBeforeWriteConfig = Field(default_factory=ReadBeforeWriteConfig)
    subagents: SubagentsConfig = Field(default_factory=SubagentsConfig)

    max_recursion_limit: int = 100

    _models_by_name: dict[str, ModelConfig] = {}
    _tools_by_name: dict[str, ToolConfig] = {}

    @model_validator(mode="after")
    def _build_indexes(self) -> "AppConfig":
        self._models_by_name = {m.name: m for m in self.models}
        self._tools_by_name = {t.name: t for t in self.tools}
        return self

    def get_model_config(self, name: str | None) -> ModelConfig | None:
        if name is None:
            return None
        return self._models_by_name.get(name)

    def get_tool_config(self, name: str) -> ToolConfig | None:
        return self._tools_by_name.get(name)

    def default_model_name(self) -> str | None:
        return self.models[0].name if self.models else None


def _resolve_env_vars(value: Any) -> Any:
    """递归展开 ``$VAR`` 环境变量引用。"""
    if isinstance(value, str):
        if value.startswith("$") and value[1:] in os.environ:
            return os.environ[value[1:]]
        return value
    if isinstance(value, dict):
        return {k: _resolve_env_vars(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_env_vars(v) for v in value]
    return value


def resolve_config_path(explicit: str | os.PathLike | None = None) -> Path:
    if explicit:
        return Path(explicit)
    env = os.environ.get("TEYMER_CONFIG_PATH") or os.environ.get("TEYMER_CONFIG_PATH")
    if env:
        return Path(env)
    # 默认：项目根目录 config.yaml（向上查找）
    cwd = Path.cwd()
    for base in [cwd, *cwd.parents]:
        candidate = base / "config.yaml"
        if candidate.exists():
            return candidate
    return Path("config.yaml")


def get_project_root() -> Path:
    """项目根目录（config.yaml 所在目录），用于解析相对路径。"""
    return resolve_config_path().parent


def resolve_data_path(path: str) -> Path:
    """把配置里的相对路径解析为基于项目根目录的绝对路径。"""
    p = Path(path)
    return p if p.is_absolute() else get_project_root() / p


def load_app_config(explicit_path: str | os.PathLike | None = None) -> AppConfig:
    path = resolve_config_path(explicit_path)
    if not path.exists():
        raise FileNotFoundError(f"配置文件不存在：{path}。请先复制 config.example.yaml 为 config.yaml。")
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    raw = _resolve_env_vars(raw)
    return AppConfig.model_validate(raw)


# —— 热重载单例——
_lock = threading.Lock()
_instance: AppConfig | None = None
_instance_mtime: float | None = None
_instance_path: Path | None = None


def get_app_config() -> AppConfig:
    global _instance, _instance_mtime, _instance_path
    path = resolve_config_path()
    mtime = path.stat().st_mtime if path.exists() else None
    with _lock:
        if _instance is None or mtime != _instance_mtime or path != _instance_path:
            _instance = load_app_config(path)
            _instance_mtime = mtime
            _instance_path = path
        return _instance
