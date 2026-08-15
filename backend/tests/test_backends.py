"""记忆后端工厂与沙箱 provider 解析测试。"""

from __future__ import annotations

from teymer.config.app_config import AppConfig
from teymer.config.subsystems import MemoryConfig
from teymer.memory.backends import HonchoBackend, Mem0Backend
from teymer.memory.manager import MemoryManager, get_memory_manager, set_memory_manager
from teymer.sandbox.sandbox_provider import SandboxProvider
from teymer.utils.reflection import resolve_class


def test_memory_backend_factory():
    set_memory_manager(None)
    assert isinstance(get_memory_manager(AppConfig(memory=MemoryConfig(backend="mem0"))), Mem0Backend)
    set_memory_manager(None)
    assert isinstance(get_memory_manager(AppConfig(memory=MemoryConfig(backend="honcho"))), HonchoBackend)
    set_memory_manager(None)
    assert isinstance(get_memory_manager(AppConfig(memory=MemoryConfig(backend="sqlite"))), MemoryManager)
    set_memory_manager(None)


def test_mem0_honcho_degrade_gracefully():
    # 未安装 SDK 时构造成功且方法返回空
    m = Mem0Backend()
    assert m.list_facts("u") == []
    assert m.search("x", user_id="u") == []
    h = HonchoBackend()
    assert h.get_context("u") == ""


def test_sandbox_providers_resolvable():
    for path in (
        "teymer.sandbox.local.local_sandbox_provider:LocalSandboxProvider",
        "teymer.sandbox.remote:DockerSandboxProvider",
        "teymer.sandbox.remote:E2BSandboxProvider",
        "teymer.sandbox.remote:AioSandboxProvider",
    ):
        assert issubclass(resolve_class(path, SandboxProvider), SandboxProvider)
