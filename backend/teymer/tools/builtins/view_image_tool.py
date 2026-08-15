"""view_image —— 记录要查看的图片（由 ViewImageMiddleware 注入 base64）。"""

from __future__ import annotations

from langchain_core.tools import tool
from langgraph.types import Command

from teymer.tools.types import Runtime


@tool
async def view_image_tool(path: str, *, runtime: Runtime) -> Command:
    """查看沙箱中的一张图片（记录后模型会收到该图片内容）。"""
    state = runtime.state or {}
    sandbox = state.get("sandbox") or {}
    sid = sandbox.get("sandbox_id") if isinstance(sandbox, dict) else None
    meta = {"mime_type": "image/png", "size": 0, "actual_path": path}
    from teymer.sandbox.sandbox_provider import get_sandbox_provider

    sb = get_sandbox_provider().get(sid) if sid else None
    if sb is not None:
        try:
            meta["actual_path"] = str(sb._resolve(path))  # noqa: SLF001 - 本地沙箱取真实路径
            meta["size"] = len(sb.download_file(path))
        except Exception:
            pass
    return Command(update={"viewed_images": {path: meta}, "messages": [{"type": "tool", "content": f"已记录图片：{path}", "tool_call_id": runtime.tool_call_id}]})
