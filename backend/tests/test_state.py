"""ThreadState reducer 测试。"""

from __future__ import annotations

import pytest

from teymer.agent.state import merge_artifacts, merge_sandbox, merge_skill_context, merge_todos, merge_viewed_images


def test_merge_artifacts_dedup():
    assert merge_artifacts(None, None) == []
    assert merge_artifacts(["a"], None) == ["a"]
    assert merge_artifacts(["a"], ["a", "b"]) == ["a", "b"]


def test_merge_todos_last_wins():
    assert merge_todos(None, [{"id": 1}]) == [{"id": 1}]
    assert merge_todos([{"id": 1}], None) == [{"id": 1}]
    assert merge_todos([{"id": 1}], []) == []


def test_merge_sandbox_conflict():
    assert merge_sandbox(None, {"sandbox_id": "s1"}) == {"sandbox_id": "s1"}
    assert merge_sandbox({"sandbox_id": "s1"}, {"sandbox_id": "s1"}) == {"sandbox_id": "s1"}
    with pytest.raises(ValueError):
        merge_sandbox({"sandbox_id": "s1"}, {"sandbox_id": "s2"})


def test_merge_viewed_images():
    assert merge_viewed_images(None, {"a": {"mime_type": "image/png", "size": 1, "actual_path": "/a"}}) == {
        "a": {"mime_type": "image/png", "size": 1, "actual_path": "/a"}
    }
    assert merge_viewed_images({"a": {"mime_type": "image/png", "size": 1, "actual_path": "/a"}}, {}) == {}


def test_merge_skill_context_caps():
    entries = [{"name": f"s{i}", "path": f"/p{i}", "description": "", "loaded_at": i} for i in range(12)]
    merged = merge_skill_context(None, entries)
    assert len(merged) == 8
    assert merged[-1]["name"] == "s11"
