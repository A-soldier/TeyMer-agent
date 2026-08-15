"""present_file —— 向用户交付最终产物，并把文件路径记入 artifacts 状态。"""

from __future__ import annotations

from langchain_core.messages import ToolMessage
from langchain_core.tools import tool
from langgraph.types import Command

from teymer.sandbox.sandbox_provider import get_sandbox_provider
from teymer.tools.types import Runtime


@tool
def present_file_tool(path: str, *, runtime: Runtime) -> Command:
    """把一个沙箱中的文件标记为最终交付物（必须先由 write_file 等工具创建）。"""
    state = runtime.state or {}
    sandbox = state.get("sandbox") or {}
    sid = sandbox.get("sandbox_id") if isinstance(sandbox, dict) else None
    sb = get_sandbox_provider().get(sid) if sid else None
    if sb is None:
        raise RuntimeError("沙箱尚未初始化")
    sb.read_file(path)  # 校验文件存在
    # 记录为相对 /mnt/user-data/ 的路径，便于前端拼接下载地址
    rel = path[len("/mnt/user-data/") :] if path.startswith("/mnt/user-data/") else path
    return Command(
        update={
            "artifacts": [rel],
            "messages": [ToolMessage(content=f"已交付文件：{path}", tool_call_id=getattr(runtime, "tool_call_id", "") or "")],
        }
    )
