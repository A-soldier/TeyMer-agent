"""RunManager —— 内存版运行记录管理。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RunRecord:
    run_id: str
    thread_id: str
    status: str = "pending"  # pending / running / success / error / interrupted
    error: str | None = None


class RunManager:
    def __init__(self):
        self._runs: dict[str, RunRecord] = {}

    def create(self, run_id: str, thread_id: str) -> RunRecord:
        rec = RunRecord(run_id=run_id, thread_id=thread_id)
        self._runs[run_id] = rec
        return rec

    def get(self, run_id: str) -> RunRecord | None:
        return self._runs.get(run_id)

    def set_status(self, run_id: str, status: str, error: str | None = None) -> None:
        rec = self._runs.get(run_id)
        if rec is not None:
            rec.status = status
            if error is not None:
                rec.error = error

    def cancel(self, run_id: str) -> None:
        self.set_status(run_id, "interrupted")
