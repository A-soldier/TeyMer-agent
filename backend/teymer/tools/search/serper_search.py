"""Serper（Google 搜索）—— 需要 SERPER_API_KEY。"""

from __future__ import annotations

import os

from langchain_core.tools import tool


@tool
def serper_search_tool(query: str, max_results: int = 5) -> str:
    """用 Serper 做 Google 搜索，返回相关结果（需要 SERPER_API_KEY）。"""
    api_key = os.environ.get("SERPER_API_KEY")
    if not api_key:
        return "错误：未配置 SERPER_API_KEY"
    import httpx

    resp = httpx.post(
        "https://google.serper.dev/search",
        json={"q": query},
        headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
        timeout=20,
    )
    results = (resp.json().get("organic") or [])[:max_results]
    if not results:
        return "(无搜索结果)"
    return "\n".join(f"- [{r.get('title', '')}]({r.get('link', '')})\n  {r.get('snippet', '')[:300]}" for r in results)
