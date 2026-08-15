"""技能发现与索引。"""

from __future__ import annotations

from pathlib import Path

from teymer.config.app_config import AppConfig, get_app_config, resolve_data_path
from teymer.skills.parser import parse_skill_file
from teymer.skills.types import CUSTOM, PUBLIC, Skill


def discover_skills(skills_path: str | Path) -> list[Skill]:
    """扫描 <skills_path>/public 与 <skills_path>/custom 下的所有 SKILL.md。"""
    base = Path(skills_path)
    skills: list[Skill] = []
    for category in (PUBLIC, CUSTOM):
        cat_dir = base / category
        if not cat_dir.is_dir():
            continue
        for skill_file in sorted(cat_dir.glob("*/SKILL.md")):
            rel = skill_file.relative_to(base).as_posix()
            skill = parse_skill_file(skill_file, category, rel)
            if skill is not None:
                skills.append(skill)
    return skills


def get_enabled_skills(app_config: AppConfig | None = None) -> list[Skill]:
    """返回启用的技能列表（默认全部启用）。"""
    config = app_config or get_app_config()
    if not config.skills.enabled:
        return []
    return [s for s in discover_skills(resolve_data_path(config.skills.path)) if s.enabled]


def find_skill(name: str, skills: list[Skill]) -> Skill | None:
    for s in skills:
        if s.name == name:
            return s
    return None
