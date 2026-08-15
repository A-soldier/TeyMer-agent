"""MCP 工具加载测试。"""

from __future__ import annotations

from teymer.mcp import get_cached_mcp_tools, load_mcp_tools, set_cached_mcp_tools


async def test_load_mcp_tools_empty():
    tools = await load_mcp_tools({})
    assert tools == []


def test_cached_mcp_tools_roundtrip():
    set_cached_mcp_tools([])
    assert get_cached_mcp_tools() == []
