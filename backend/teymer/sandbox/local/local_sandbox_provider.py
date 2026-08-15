"""本地沙箱 provider 。"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from teymer.config.app_config import get_app_config
from teymer.sandbox.local.local_sandbox import LocalSandbox
from teymer.sandbox.sandbox import Sandbox
from teymer.sandbox.sandbox_provider import SandboxProvider


def _home_dir() -> Path:
    env = os.environ.get("TEYMER_HOME") or os.environ.get("TEYMER_HOME")
    return Path(env) if env else Path.cwd() / ".teymer"


class LocalSandboxProvider(SandboxProvider):
    """在 ``<home>/users/<uid>/threads/<tid>/`` 下为每个会话创建本地沙箱。"""

    def __init__(self, *, skills_dir: str | os.PathLike | None = None):
        self._sandboxes: dict[str, LocalSandbox] = {}
        self._skills_dir = skills_dir

    def _skills_path(self) -> Path | None:
        if self._skills_dir:
            return Path(self._skills_dir)
        from teymer.config.app_config import resolve_data_path

        cfg = get_app_config().skills
        return resolve_data_path(cfg.path) if cfg.path else None

    def acquire(self, thread_id: str, *, user_id: str | None = None) -> str:
        uid = user_id or "default"
        root = _home_dir() / "users" / uid / "threads" / thread_id
        sandbox = LocalSandbox(root, skills_dir=self._skills_path())
        self._sandboxes[thread_id] = sandbox
        return thread_id

    def get(self, sandbox_id: str) -> Sandbox | None:
        return self._sandboxes.get(sandbox_id)

    def release(self, sandbox_id: str) -> None:
        self._sandboxes.pop(sandbox_id, None)

    def reset(self) -> None:
        self._sandboxes.clear()
        home = _home_dir()
        if home.exists():
            shutil.rmtree(home, ignore_errors=True)
