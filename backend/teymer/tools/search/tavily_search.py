"""Tavily 网页搜索。"""

from __future__ import annotations

import os

from langchain_core.tools import tool


@tool
def tavily_search_tool(query: str, max_results: int = 5) -> str:
    """用 Tavily 搜索网页，返回相关结果（需要 TAVILY_API_KEY）。"""
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "错误：未配置 TAVILY_API_KEY，请改用 ddg_search_tool（DuckDuckGo）。"
    from tavily import TavilyClient

    resp = TavilyClient(api_key=api_key).search(query, max_results=max_results)
    results = resp.get("results", [])
    if not results:
        return "(无搜索结果)"
    lines = []
    for r in results:
        lines.append(f"- [{r.get('title', '')}]({r.get('url', '')})\n  {r.get('content', '')[:300]}")
    return "\n".join(lines)
