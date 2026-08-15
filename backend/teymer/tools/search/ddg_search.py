"""DuckDuckGo 网页搜索（免费，无需 API key）。"""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def ddg_search_tool(query: str, max_results: int = 5) -> str:
    """用 DuckDuckGo 搜索网页，返回相关结果（免费，无需 API key）。"""
    from ddgs import DDGS

    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=max_results))
    if not results:
        return "(无搜索结果)"
    lines = []
    for r in results:
        lines.append(f"- [{r.get('title', '')}]({r.get('href', '')})\n  {r.get('body', '')[:300]}")
    return "\n".join(lines)
