"""Gateway 路由（精简版）。"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel

from gateway.auth import (
    auth_disabled,
    create_token,
    decode_token,
    get_current_user,
    get_user_repo,
    verify_password,
)
from gateway.deps import get_client, get_memory_manager, get_thread_store
from gateway.services import sse_run
from teymer.sandbox.sandbox_provider import get_sandbox_provider

api = APIRouter(prefix="/api")


class RunRequest(BaseModel):
    input: str
    thread_id: str | None = None
    model_name: str | None = None
    thinking_enabled: bool = True
    subagent_enabled: bool = False


class LoginBody(BaseModel):
    email: str
    password: str


# —— 基础 ——
@api.get("/health")
def health():
    return {"status": "ok"}


@api.get("/features")
def features():
    return {"agents_api": False, "browser_control": False}


# —— 模型 / 技能 ——
@api.get("/models")
def list_models(user=Depends(get_current_user)):
    return get_client().list_models()


@api.get("/skills")
def list_skills(user=Depends(get_current_user)):
    return get_client().list_skills()


# —— 会话 ——
@api.post("/threads")
def create_thread(body: dict, user=Depends(get_current_user)):
    thread_id = body.get("thread_id") or uuid.uuid4().hex
    get_thread_store().upsert(thread_id, user_id=user["id"], title=body.get("title"))
    return {"thread_id": thread_id}


@api.get("/threads")
def list_threads(user=Depends(get_current_user)):
    return {"threads": get_thread_store().list(user["id"])}


@api.get("/threads/{thread_id}")
def get_thread(thread_id: str, user=Depends(get_current_user)):
    meta = get_thread_store().get(thread_id)
    if meta is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return meta


@api.get("/threads/{thread_id}/messages")
async def get_thread_messages(thread_id: str, user=Depends(get_current_user)):
    from teymer.runtime.checkpointer import get_checkpointer
    from teymer.runtime.worker import serialize_state

    checkpoint = await get_checkpointer().aget({"configurable": {"thread_id": thread_id}})
    if checkpoint is None:
        return {"messages": []}
    return serialize_state(checkpoint.get("channel_values") or {})


@api.delete("/threads/{thread_id}")
def delete_thread(thread_id: str, user=Depends(get_current_user)):
    get_thread_store().delete(thread_id)
    return {"ok": True}


# —— 运行（SSE 流式）——
@api.post("/runs/stream")
async def stream_run(req: RunRequest, user=Depends(get_current_user)):
    thread_id = req.thread_id or uuid.uuid4().hex
    get_thread_store().upsert(thread_id, user_id=user["id"])
    return await sse_run(
        get_client(),
        req.input,
        thread_id,
        user_id=user["id"],
        model_name=req.model_name,
        thinking_enabled=req.thinking_enabled,
        subagent_enabled=req.subagent_enabled,
    )


# —— 文件（artifacts 下载）——
@api.get("/threads/{thread_id}/artifacts/{path:path}")
def get_artifact(thread_id: str, path: str, user=Depends(get_current_user)):
    provider = get_sandbox_provider()
    sid = provider.acquire(thread_id, user_id=user["id"])
    sandbox = provider.get(sid)
    if sandbox is None:
        raise HTTPException(status_code=404, detail="沙箱不存在")
    try:
        data = sandbox.download_file(f"/mnt/user-data/{path}")
    except (ValueError, OSError):
        raise HTTPException(status_code=404, detail="文件不存在")
    return Response(content=data, media_type="application/octet-stream")


@api.get("/threads/{thread_id}/workspace")
def list_workspace(thread_id: str, user=Depends(get_current_user)):
    provider = get_sandbox_provider()
    sid = provider.acquire(thread_id, user_id=user["id"])
    sandbox = provider.get(sid)
    if sandbox is None:
        return {"files": []}
    try:
        files = sandbox.list_dir("/mnt/user-data", max_depth=4)
    except Exception:
        files = []
    return {"files": sorted(f for f in files if f)}


# —— 记忆 ——
@api.get("/memory")
def list_memory(user=Depends(get_current_user)):
    return {"facts": get_memory_manager().list_facts(user["id"])}


# —— 鉴权 ——
@api.get("/auth/status")
def auth_status():
    return {"disabled": auth_disabled(), "needs_setup": get_user_repo().count() == 0}


@api.get("/auth/me")
def auth_me(user=Depends(get_current_user)):
    return {"user": user}


@api.post("/auth/login")
def login(body: LoginBody, response: Response):
    user = get_user_repo().get_by_email(body.email)
    if user is None or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    token = create_token(user["id"], user["email"])
    response.set_cookie("access_token", token, httponly=True, samesite="lax")
    return {"ok": True, "user": {"id": user["id"], "email": user["email"]}}


@api.post("/auth/setup")
def setup(body: LoginBody, response: Response):
    repo = get_user_repo()
    if repo.count() > 0:
        raise HTTPException(status_code=409, detail="已初始化，请直接登录")
    user = repo.create_user("admin", body.email, body.password, role="admin")
    token = create_token(user["id"], user["email"])
    response.set_cookie("access_token", token, httponly=True, samesite="lax")
    return {"ok": True, "user": {"id": user["id"], "email": user["email"]}}


@api.post("/auth/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"ok": True}
