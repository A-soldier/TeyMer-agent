"""Exa 语义搜索 —— 需要 EXA_API_KEY。"""

from __future__ import annotations

import os

from langchain_core.tools import tool


@tool
def exa_search_tool(query: str, max_results: int = 5) -> str:
    """用 Exa 做语义搜索并抓取正文，返回相关结果（需要 EXA_API_KEY）。"""
    api_key = os.environ.get("EXA_API_KEY")
    if not api_key:
        return "错误：未配置 EXA_API_KEY"
    try:
        from exa_py import Exa
    except ImportError:
        return "错误：未安装 exa-py，请 pip install exa-py"
    results = Exa(api_key).search_and_contents(query, num_results=max_results, text=True).results
    if not results:
        return "(无搜索结果)"
    return "\n".join(f"- [{r.title}]({r.url})\n  {(r.text or '')[:300]}" for r in results)
