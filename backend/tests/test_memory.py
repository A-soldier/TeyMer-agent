"""长期记忆存储与检索测试。"""

from __future__ import annotations

from teymer.memory.manager import MemoryManager, set_memory_manager
from teymer.memory.tools import MEMORY_TOOLS


def test_memory_crud(tmp_path):
    mgr = MemoryManager(tmp_path / "mem.db")
    mgr.add_fact("u1", "用户偏好 Python")
    mgr.add_fact("u1", "用户喜欢简洁代码")
    mgr.add_fact("u2", "另一位用户")
    assert mgr.list_facts("u1") == ["用户偏好 Python", "用户喜欢简洁代码"]
    assert mgr.list_facts("u2") == ["另一位用户"]


def test_memory_search_and_context(tmp_path):
    mgr = MemoryManager(tmp_path / "mem.db")
    mgr.add_fact("u1", "用户常用 React 和 TypeScript")
    mgr.add_fact("u1", "用户喜欢做数据分析")
    hits = mgr.search("react", user_id="u1")
    assert hits and "React" in hits[0]
    ctx = mgr.get_context("u1")
    assert "React" in ctx and "数据分析" in ctx


def test_memory_tools_exist():
    names = {t.name for t in MEMORY_TOOLS}
    assert names == {"memory_search_tool", "memory_add_tool"}
