"""沙箱工具（bash/ls/glob/grep/read/write/str_replace）。

每个工具通过 ``runtime: Runtime``（LangChain 注入的 ToolRuntime）取得当前会话的沙箱。
"""

from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from teymer.sandbox.sandbox import Sandbox
from teymer.sandbox.sandbox_provider import get_sandbox_provider
from teymer.tools.types import Runtime


def _sandbox_from(runtime: Runtime) -> Sandbox:
    state = runtime.state or {}
    sandbox = state.get("sandbox") or {}
    sid = sandbox.get("sandbox_id") if isinstance(sandbox, dict) else None
    sb = get_sandbox_provider().get(sid) if sid else None
    if sb is None:
        raise RuntimeError("沙箱尚未初始化")
    return sb


@tool
def bash_tool(command: str, *, runtime: Runtime) -> str:
    """在沙箱工作区中执行一条 bash 命令并返回输出。"""
    return _sandbox_from(runtime).execute_command(command)


@tool
def ls_tool(path: str, *, runtime: Runtime) -> str:
    """列出沙箱中指定目录的内容（递归，最多两层）。"""
    entries = _sandbox_from(runtime).list_dir(path, max_depth=2)
    return "\n".join(entries) if entries else "(空目录)"


@tool
def read_file_tool(path: str, start_line: int | None = None, end_line: int | None = None, *, runtime: Runtime) -> str:
    """读取沙箱中的文本文件，可指定行范围。"""
    return _sandbox_from(runtime).read_file(path, start_line, end_line)


@tool
def write_file_tool(path: str, content: str, append: bool = False, *, runtime: Runtime) -> str:
    """向沙箱写入（或追加）文本文件。"""
    _sandbox_from(runtime).write_file(path, content, append=append)
    return f"已写入 {path}"


@tool
def str_replace_tool(path: str, old_str: str, new_str: str, *, runtime: Runtime) -> str:
    """在文件中用 new_str 替换唯一出现的 old_str（diff 式编辑）。"""
    sb = _sandbox_from(runtime)
    content = sb.read_file(path)
    count = content.count(old_str)
    if count == 0:
        raise ValueError(f"未找到要替换的文本：{old_str!r}")
    if count > 1:
        raise ValueError(f"要替换的文本出现 {count} 次，必须唯一。请提供更长的上下文。")
    sb.write_file(path, content.replace(old_str, new_str))
    return f"已在 {path} 完成替换"


@tool
def glob_tool(path: str, pattern: str, *, runtime: Runtime) -> str:
    """按 glob 模式在沙箱中查找文件。"""
    matches, truncated = _sandbox_from(runtime).glob(path, pattern)
    out = "\n".join(matches) or "(无匹配)"
    return out + ("\n…(结果已截断)" if truncated else "")


@tool
def grep_tool(path: str, pattern: str, glob: str | None = None, *, runtime: Runtime) -> str:
    """在沙箱文件中按正则搜索内容。"""
    matches, truncated = _sandbox_from(runtime).grep(path, pattern, glob=glob)
    lines = [f"{m.path}:{m.line_number}: {m.line}" for m in matches]
    out = "\n".join(lines) or "(无匹配)"
    return out + ("\n…(结果已截断)" if truncated else "")


SANDBOX_TOOLS: list[Any] = [bash_tool, ls_tool, read_file_tool, write_file_tool, str_replace_tool, glob_tool, grep_tool]
