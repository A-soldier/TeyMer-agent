"""会话元数据存储测试。"""

from __future__ import annotations

from teymer.persistence import ThreadMetaStore


def test_thread_meta_crud(tmp_path):
    store = ThreadMetaStore(tmp_path / "state.db")
    store.upsert("t1", title="标题一", user_id="u1")
    assert store.get("t1")["title"] == "标题一"
    store.upsert("t2", user_id="u1")
    assert len(store.list(user_id="u1")) == 2
    store.upsert("t1", title="新标题")  # 更新标题
    assert store.get("t1")["title"] == "新标题"
    store.delete("t1")
    assert store.get("t1") is None
