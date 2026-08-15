"""工具运行时类型别名 。

``ToolRuntime[ContextT, StateT]``（langgraph 注入），``.state`` 为当前会话状态。
"""

from __future__ import annotations

from typing import Any

from langchain.tools import ToolRuntime

from teymer.agent.state import ThreadState

Runtime = ToolRuntime[dict[str, Any], ThreadState]
