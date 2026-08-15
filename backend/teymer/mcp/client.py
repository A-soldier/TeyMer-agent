"""MCP 客户端 —— 用 langchain-mcp-adapters 把 MCP server 转为 LangChain 工具。"""

from __future__ import annotations

from typing import Any

_cached_tools: list[Any] = []
_client: Any = None


async def load_mcp_tools(servers: dict[str, dict]) -> list[Any]:
    """连接 MCP servers 并返回扁平化的 LangChain 工具列表。"""
    global _client
    if not servers:
        return []
    from langchain_mcp_adapters.client import MultiServerMCPClient

    _client = MultiServerMCPClient(servers)
    result = await _client.get_tools()
    tools: list[Any] = []
    values = result.values() if isinstance(result, dict) else result
    for val in values:
        tools.extend(val if isinstance(val, list) else [val])
    _cached_tools = tools
    return tools


def get_cached_mcp_tools() -> list[Any]:
    """返回已缓存的 MCP 工具（无则空列表）。"""
    return list(_cached_tools)


def set_cached_mcp_tools(tools: list[Any]) -> None:
    """测试注入用。"""
    global _cached_tools
    _cached_tools = list(tools)
