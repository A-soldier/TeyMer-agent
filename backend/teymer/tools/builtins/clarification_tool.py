"""ask_clarification —— 向用户提问澄清（由 ClarificationMiddleware 拦截为中断）。"""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def ask_clarification_tool(question: str, options: list[str] | None = None, placeholder: str | None = None) -> str:
    """当任务缺少关键信息、或需要在多个方案之间由用户拍板时，向用户提问。

    仅在确实无法自行合理推断时使用。options 提供可选项时，用户会从中选择。
    """
    return "需要用户澄清"
