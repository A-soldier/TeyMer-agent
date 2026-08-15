"""会话目标状态（/goal 完成条件）。"""

from __future__ import annotations

from typing import NotRequired, TypedDict


class GoalState(TypedDict):
    condition: NotRequired[str | None]
    satisfied: NotRequired[bool]
