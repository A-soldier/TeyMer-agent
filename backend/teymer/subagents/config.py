"""子智能体配置与注册表（general-purpose + bash 两类）。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SubagentConfig:
    name: str
    description: str
    system_prompt: str
    tools: list[str] | None = None  # 工具白名单；None = 继承全部
    disallowed_tools: list[str] = field(default_factory=lambda: ["task_tool", "ask_clarification_tool"])
    model: str | None = None  # None = 继承父智能体模型
    max_turns: int = 50
    timeout_seconds: float = 300.0
    max_tokens: int | None = None  # 子智能体 token 上限


_GENERAL_PURPOSE_PROMPT = """\
你是一个专注执行的子智能体，负责完成委派给你的单一子任务。
- 在给定的沙箱里独立完成工作，返回简洁的最终结果。
- 不要反过来委派（没有 task 工具），也不要向用户提问。
- 完成后返回最终答案或产出文件路径。
"""

_BASH_PROMPT = """\
你是一个命令/文件类子智能体，只用 shell 与文件工具完成委派的任务。
- 用 bash 与文件工具实际执行，返回命令输出或最终文件路径。
- 完成后返回简洁结果。
"""

BUILTIN_SUBAGENTS: dict[str, SubagentConfig] = {
    "general-purpose": SubagentConfig(
        name="general-purpose",
        description="完成委派的单一子任务（通用）",
        system_prompt=_GENERAL_PURPOSE_PROMPT,
        max_turns=100,
    ),
    "bash": SubagentConfig(
        name="bash",
        description="命令/文件类子任务",
        system_prompt=_BASH_PROMPT,
        tools=["bash_tool", "ls_tool", "read_file_tool", "write_file_tool", "str_replace_tool", "glob_tool", "grep_tool"],
        max_turns=60,
    ),
}


def get_subagent_config(name: str) -> SubagentConfig | None:
    return BUILTIN_SUBAGENTS.get(name)


def get_available_subagent_names() -> list[str]:
    return list(BUILTIN_SUBAGENTS.keys())
