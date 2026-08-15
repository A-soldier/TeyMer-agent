"""智能体工厂 。

用 LangChain ``create_agent`` + 20 个精简中间件 + ThreadState 组装 lead agent。
"""

from __future__ import annotations

import logging
from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.runnables import RunnableConfig

from teymer.agent.middlewares.clarification_middleware import ClarificationMiddleware
from teymer.agent.middlewares.dangling_tool_call_middleware import DanglingToolCallMiddleware
from teymer.agent.middlewares.dynamic_context_middleware import DynamicContextMiddleware
from teymer.agent.middlewares.loop_detection_middleware import LoopDetectionMiddleware
from teymer.agent.middlewares.read_before_write_middleware import ReadBeforeWriteMiddleware
from teymer.agent.middlewares.skill_activation_middleware import SkillActivationMiddleware
from teymer.agent.middlewares.subagent_limit_middleware import SubagentLimitMiddleware
from teymer.agent.middlewares.summarization_middleware import SummarizationMiddleware
from teymer.agent.middlewares.system_message_coalescing_middleware import SystemMessageCoalescingMiddleware
from teymer.agent.middlewares.terminal_response_middleware import TerminalResponseMiddleware
from teymer.agent.middlewares.thread_data_middleware import ThreadDataMiddleware
from teymer.agent.middlewares.title_middleware import TitleMiddleware
from teymer.agent.middlewares.todo_middleware import TodoMiddleware
from teymer.agent.middlewares.token_budget_middleware import TokenBudgetMiddleware
from teymer.agent.middlewares.token_usage_middleware import TokenUsageMiddleware
from teymer.agent.middlewares.tool_error_handling_middleware import ToolErrorHandlingMiddleware
from teymer.agent.middlewares.uploads_middleware import UploadsMiddleware
from teymer.agent.middlewares.view_image_middleware import ViewImageMiddleware
from teymer.agent.prompt import build_system_prompt
from teymer.agent.state import ThreadState
from teymer.config.app_config import AppConfig, get_app_config
from teymer.memory.middleware import MemoryMiddleware
from teymer.models import create_chat_model
from teymer.sandbox.middleware import SandboxMiddleware
from teymer.skills.catalog import get_enabled_skills
from teymer.skills.types import Skill
from teymer.tools import get_available_tools

logger = logging.getLogger(__name__)


def _get_runtime_config(config: RunnableConfig) -> dict:
    cfg = dict(config.get("configurable") or {})
    context = config.get("context") or {}
    if isinstance(context, dict):
        cfg.update(context)
    return cfg


def _resolve_model_name(requested: str | None, app_config: AppConfig) -> str:
    default = app_config.default_model_name()
    if default is None:
        raise ValueError("未配置任何模型。请在 config.yaml 的 models 中至少配置一个。")
    if requested and app_config.get_model_config(requested):
        return requested
    return default


def build_middlewares(
    config: RunnableConfig,
    app_config: AppConfig,
    skills: list[Skill],
    model_name: str | None = None,
) -> list[AgentMiddleware]:
    """组装中间件链（顺序即优先级），共 20 个。"""
    cfg = _get_runtime_config(config)
    is_plan_mode = bool(cfg.get("is_plan_mode", False))
    subagent_enabled = bool(cfg.get("subagent_enabled", False))

    middlewares: list[AgentMiddleware] = [
        ThreadDataMiddleware(),
        UploadsMiddleware(),
        SandboxMiddleware(),
        DanglingToolCallMiddleware(),
        ToolErrorHandlingMiddleware(),
        DynamicContextMiddleware(app_config),
        SkillActivationMiddleware(skills),
        SummarizationMiddleware(app_config),
    ]

    if is_plan_mode:
        middlewares.append(TodoMiddleware())

    if app_config.token_usage.enabled:
        middlewares.append(TokenUsageMiddleware())

    middlewares.append(TitleMiddleware(app_config))
    middlewares.append(MemoryMiddleware(app_config))

    model_config = app_config.get_model_config(model_name) if model_name else None
    if model_config is not None and model_config.supports_vision:
        middlewares.append(ViewImageMiddleware())

    middlewares.append(SystemMessageCoalescingMiddleware())

    if subagent_enabled:
        middlewares.append(SubagentLimitMiddleware(max_total=app_config.subagents.max_total))

    if app_config.loop_detection.enabled:
        middlewares.append(LoopDetectionMiddleware(max_repeated=app_config.loop_detection.max_repeated_tool_calls))

    if app_config.token_budget.enabled:
        middlewares.append(TokenBudgetMiddleware(hard_limit_tokens=app_config.token_budget.hard_limit_tokens))

    if app_config.read_before_write.enabled:
        middlewares.append(ReadBeforeWriteMiddleware(enabled=True))

    middlewares.append(TerminalResponseMiddleware())
    # ClarificationMiddleware 必须最后
    middlewares.append(ClarificationMiddleware())
    return middlewares


def make_agent(config: RunnableConfig) -> Any:
    """LangGraph 图工厂；签名兼容 LangGraph Server（供运行时按 thread 调用）。"""
    cfg = _get_runtime_config(config)
    app_config = cfg.get("app_config") if isinstance(cfg.get("app_config"), AppConfig) else get_app_config()

    model_name = _resolve_model_name(cfg.get("model_name") or cfg.get("model"), app_config)
    thinking_enabled = bool(cfg.get("thinking_enabled", True))
    reasoning_effort = cfg.get("reasoning_effort")
    subagent_enabled = bool(cfg.get("subagent_enabled", False))

    skills = get_enabled_skills(app_config)
    tools = get_available_tools(model_name=model_name, subagent_enabled=subagent_enabled, app_config=app_config)
    middlewares = build_middlewares(config, app_config, skills, model_name=model_name)

    logger.info("创建智能体 model=%s thinking=%s subagent=%s tools=%d skills=%d middlewares=%d", model_name, thinking_enabled, subagent_enabled, len(tools), len(skills), len(middlewares))

    from teymer.runtime.checkpointer import get_checkpointer

    return create_agent(
        model=create_chat_model(
            name=model_name,
            thinking_enabled=thinking_enabled,
            reasoning_effort=reasoning_effort,
            app_config=app_config,
        ),
        tools=tools,
        middleware=middlewares,
        system_prompt=build_system_prompt(skills),
        state_schema=ThreadState,
        checkpointer=get_checkpointer(),
    )
