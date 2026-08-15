"""list_uploaded_files —— 列出会话上传文件。"""

from __future__ import annotations

from langchain_core.tools import tool

from teymer.tools.types import Runtime


@tool
def list_uploaded_files_tool(*, runtime: Runtime) -> str:
    """列出用户上传到当前会话的文件。"""
    files = (runtime.state or {}).get("uploaded_files") or []
    if not files:
        return "（无上传文件）"
    lines = []
    for f in files:
        name = f.get("name") if isinstance(f, dict) else str(f)
        lines.append(f"- {name}")
    return "\n".join(lines)
