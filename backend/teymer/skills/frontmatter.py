"""SKILL.md frontmatter 解析。"""

from __future__ import annotations

import re

import yaml

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


def split_skill_markdown(content: str) -> tuple[dict | None, str]:
    """把 SKILL.md 拆成 (frontmatter dict | None, 正文)。无 frontmatter 时返回 (None, 原文)。"""
    m = _FRONTMATTER_RE.match(content)
    if not m:
        return None, content
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return None, content
    if not isinstance(data, dict):
        return None, content
    return data, content[m.end():]
