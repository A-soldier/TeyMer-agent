"""Firecrawl 搜索并抓取 —— 需要 FIRECRAWL_API_KEY。"""

from __future__ import annotations

import os

from langchain_core.tools import tool


@tool
def firecrawl_search_tool(query: str, max_results: int = 5) -> str:
    """用 Firecrawl 搜索并抓取网页正文，返回相关结果（需要 FIRECRAWL_API_KEY）。"""
    api_key = os.environ.get("FIRECRAWL_API_KEY")
    if not api_key:
        return "错误：未配置 FIRECRAWL_API_KEY"
    try:
        from firecrawl import FirecrawlApp
    except ImportError:
        return "错误：未安装 firecrawl-py，请 pip install firecrawl-py"
    resp = FirecrawlApp(api_key=api_key).search(query, params={"limit": max_results})
    results = resp.get("data") or []
    if not results:
        return "(无搜索结果)"
    return "\n".join(f"- [{r.get('title', '')}]({r.get('url', '')})\n  {r.get('description', '')[:300]}" for r in results)
