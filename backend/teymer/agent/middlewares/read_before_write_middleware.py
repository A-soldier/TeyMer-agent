"""ReadBeforeWriteMiddleware —— 写文件前必须先用 read_file 读取过。"""

from __future__ import annotations

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

from teymer.agent.state import ThreadState

_READ_TOOL = "read_file_tool"
_WRITE_TOOLS = {"write_file_tool", "str_replace_tool"}


class ReadBeforeWriteMiddleware(AgentMiddleware):
    state_schema = ThreadState

    def __init__(self, enabled: bool = False):
        self.enabled = enabled
        self._read_paths: set[str] = set()

    async def awrap_tool_call(self, request, handler):
        if not self.enabled:
            return await handler(request)
        tool_call = request.tool_call or {}
        name = tool_call.get("name")
        args = tool_call.get("args") or {}
        path = args.get("path") if isinstance(args, dict) else None

        if name == _READ_TOOL:
            result = await handler(request)
            if path:
                self._read_paths.add(path)
            return result
        if name in _WRITE_TOOLS and path and path not in self._read_paths:
            return ToolMessage(
                content=f"拒绝写入：必须先 read_file 读取 {path} 后才能修改（read-before-write 策略）",
                tool_call_id=tool_call.get("id", ""),
            )
        return await handler(request)
