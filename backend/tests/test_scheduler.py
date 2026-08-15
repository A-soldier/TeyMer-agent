"""调度时间计算测试。"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from teymer.scheduler import next_run_at


def test_once_future():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    future = (now + timedelta(hours=1)).isoformat()
    assert next_run_at("once", future, after=now) is not None


def test_once_past_returns_none():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    past = (now - timedelta(hours=1)).isoformat()
    assert next_run_at("once", past, after=now) is None


def test_cron_next():
    now = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    nxt = next_run_at("cron", "0 9 * * *", after=now)
    assert nxt is not None and nxt > now
