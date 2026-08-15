"""沙箱 provider 抽象与单例 。"""

from __future__ import annotations

from abc import ABC, abstractmethod

from teymer.sandbox.sandbox import Sandbox


class SandboxProvider(ABC):
    """沙箱生命周期管理。"""

    @abstractmethod
    def acquire(self, thread_id: str, *, user_id: str | None = None) -> str:
        """为会话创建/复用沙箱，返回 sandbox_id。"""

    async def acquire_async(self, thread_id: str, *, user_id: str | None = None) -> str:
        return self.acquire(thread_id, user_id=user_id)

    @abstractmethod
    def get(self, sandbox_id: str) -> Sandbox | None:
        """按 id 取沙箱。"""

    @abstractmethod
    def release(self, sandbox_id: str) -> None:
        """释放沙箱。"""

    def reset(self) -> None:
        """清空所有沙箱（测试用）。"""


_provider: SandboxProvider | None = None


def get_sandbox_provider() -> SandboxProvider:
    global _provider
    if _provider is None:
        from teymer.config.app_config import get_app_config
        from teymer.utils.reflection import resolve_class

        cfg = get_app_config().sandbox
        _provider = resolve_class(cfg.use, SandboxProvider)()
    return _provider


def set_sandbox_provider(provider: SandboxProvider | None) -> None:
    """测试注入用。"""
    global _provider
    _provider = provider
