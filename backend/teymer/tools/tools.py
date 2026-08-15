"""工具注册 。"""

from __future__ import annotations

from typing import Any

from teymer.config.app_config import AppConfig, get_app_config
from teymer.sandbox.tools import SANDBOX_TOOLS
from teymer.tools.builtins import ask_clarification_tool, list_uploaded_files_tool, present_file_tool
from teymer.tools.builtins.view_image_tool import view_image_tool
from teymer.tools.search import ddg_search_tool, exa_search_tool, firecrawl_search_tool, serper_search_tool, tavily_search_tool
from teymer.utils.reflection import resolve_variable

BUILTIN_TOOLS: list[Any] = [present_file_tool, ask_clarification_tool, list_uploaded_files_tool, view_image_tool]


def _dedup_by_name(tools: list[Any]) -> list[Any]:
    """按 tool.name 去重，配置声明的工具优先。"""
    seen: dict[str, Any] = {}
    ordered: list[str] = []
    for t in tools:
        name = getattr(t, "name", None)
        if name is None:
            continue
        if name not in seen:
            seen[name] = t
            ordered.append(name)
    return [seen[n] for n in ordered]


def get_available_tools(
    model_name: str | None = None,
    groups: list[str] | None = None,
    subagent_enabled: bool = False,
    app_config: AppConfig | None = None,
) -> list[Any]:
    """组装智能体可用的完整工具集。

    顺序：配置声明工具 → 沙箱工具 → 内置工具 →（后续阶段）记忆工具 / task 工具 / MCP 工具。
    """
    config = app_config or get_app_config()
    tools: list[Any] = []

    for tc in config.tools:
        if not tc.enabled:
            continue
        if groups is not None and tc.group not in groups:
            continue
        tools.append(resolve_variable(tc.use))

    tools.extend(SANDBOX_TOOLS)
    tools.extend(BUILTIN_TOOLS)
    tools.extend([tavily_search_tool, ddg_search_tool, serper_search_tool, exa_search_tool, firecrawl_search_tool])

    # 记忆工具（长期记忆检索/写入）
    if config.memory.enabled:
        try:
            from teymer.memory.tools import MEMORY_TOOLS

            tools.extend(MEMORY_TOOLS)
        except Exception:  # pragma: no cover
            pass

    # MCP 工具（由 gateway 启动时加载并缓存）
    if config.mcp.enabled:
        from teymer.mcp import get_cached_mcp_tools

        tools.extend(get_cached_mcp_tools())

    # 子智能体 task 工具（Phase 3 实装；占位避免 import 失败）
    if subagent_enabled:
        try:
            from teymer.subagents.task_tool import task_tool

            tools.append(task_tool)
        except Exception:  # pragma: no cover - 尚未实装时静默跳过
            pass

    return _dedup_by_name(tools)
