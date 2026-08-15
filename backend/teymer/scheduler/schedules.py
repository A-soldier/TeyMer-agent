"""调度时间计算（once / cron）。"""

from __future__ import annotations

from datetime import datetime, timezone

from croniter import croniter


def next_run_at(schedule_type: str, schedule: str, *, after: datetime) -> datetime | None:
    """计算下一次运行时间；once 型已过期则返回 None。"""
    if schedule_type == "once":
        ts = datetime.fromisoformat(schedule)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return ts if ts > after else None
    if schedule_type == "cron":
        base = after if after.tzinfo else after.replace(tzinfo=timezone.utc)
        return croniter(schedule, base).get_next(datetime)
    raise ValueError(f"不支持的调度类型：{schedule_type}")
