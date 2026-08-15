"""SKILL.md 解析为 Skill。"""

from __future__ import annotations

from pathlib import Path

from teymer.skills.frontmatter import split_skill_markdown
from teymer.skills.types import Skill


def parse_skill_file(skill_file: Path, category: str, relative_path: str) -> Skill | None:
    """解析单个 SKILL.md；缺少 name/description 时返回 None。"""
    try:
        content = skill_file.read_text(encoding="utf-8")
    except OSError:
        return None
    frontmatter, _body = split_skill_markdown(content)
    if frontmatter is None:
        return None
    name = frontmatter.get("name")
    description = frontmatter.get("description")
    if not name or not description:
        return None
    allowed_tools = frontmatter.get("allowed-tools") or []
    return Skill(
        name=str(name),
        description=str(description),
        skill_dir=skill_file.parent,
        skill_file=skill_file,
        relative_path=relative_path,
        category=category,
        allowed_tools=list(allowed_tools),
    )
