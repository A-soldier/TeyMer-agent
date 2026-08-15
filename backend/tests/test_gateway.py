"""Gateway HTTP 接口测试（无鉴权模式）。"""

from __future__ import annotations

from fastapi.testclient import TestClient

import gateway.auth as auth_mod
from gateway.app import app


def _client(monkeypatch):
    monkeypatch.setenv("TEYMER_AUTH_DISABLED", "1")
    auth_mod._user_repo = None  # 重置用户仓库单例
    return TestClient(app)


def test_health(monkeypatch, teymer_env):
    c = _client(monkeypatch)
    assert c.get("/api/health").json() == {"status": "ok"}


def test_list_models_and_skills(monkeypatch, teymer_env):
    c = _client(monkeypatch)
    models = c.get("/api/models").json()["models"]
    assert models[0]["name"] == "test-model"
    assert c.get("/api/skills").json()["skills"] == []


def test_thread_crud(monkeypatch, teymer_env):
    c = _client(monkeypatch)
    created = c.post("/api/threads", json={"title": "测试会话"}).json()
    thread_id = created["thread_id"]
    threads = c.get("/api/threads").json()["threads"]
    assert any(t["thread_id"] == thread_id for t in threads)
    c.delete(f"/api/threads/{thread_id}")
    assert c.get("/api/threads").json()["threads"] == []


def test_auth_setup_and_login(monkeypatch, teymer_env, tmp_path):
    monkeypatch.delenv("TEYMER_AUTH_DISABLED", raising=False)
    auth_mod._user_repo = None
    c = TestClient(app)
    # 未登录时 /api/models 应 401
    assert c.get("/api/models").status_code == 401
    # 首次 setup 创建管理员并登录
    r = c.post("/api/auth/setup", json={"email": "a@b.c", "password": "secret123"})
    assert r.status_code == 200
    assert c.get("/api/auth/me").json()["user"]["email"] == "a@b.c"
    # 登出后再登录
    c.post("/api/auth/logout")
    assert c.get("/api/models").status_code == 401
    r = c.post("/api/auth/login", json={"email": "a@b.c", "password": "secret123"})
    assert r.status_code == 200
    assert c.get("/api/models").status_code == 200


def test_memory_endpoint(monkeypatch, teymer_env):
    c = _client(monkeypatch)
    assert c.get("/api/memory").json() == {"facts": []}
