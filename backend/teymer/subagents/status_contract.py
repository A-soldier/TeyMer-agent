"""子智能体状态合约。"""

from __future__ import annotations

from dataclasses import dataclass

SUBAGENT_STATUS_VALUES = ("completed", "failed", "cancelled", "timed_out")
SUBAGENT_STOP_REASONS = ("token_capped", "turn_capped", "loop_capped")


@dataclass
class SubagentResult:
    task_id: str
    status: str  # completed / failed / cancelled / timed_out
    output: str = ""
    stop_reason: str | None = None
    token_usage: dict | None = None
