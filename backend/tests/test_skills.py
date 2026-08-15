"""技能系统测试。"""

from __future__ import annotations

from teymer.skills.catalog import discover_skills, find_skill
from teymer.skills.parser import parse_skill_file


def _write_skill(base, name, description, body="正文"):
    d = base / "public" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {description}\n---\n\n{body}", encoding="utf-8")


def test_discover_skills(tmp_path):
    _write_skill(tmp_path, "deep-research", "研究")
    _write_skill(tmp_path, "data-analysis", "分析", "allowed-tools 未设置")
    skills = discover_skills(tmp_path)
    names = {s.name for s in skills}
    assert names == {"deep-research", "data-analysis"}


def test_parse_skill_missing_name(tmp_path):
    f = tmp_path / "SKILL.md"
    f.write_text("---\ndescription: x\n---\nbody", encoding="utf-8")
    assert parse_skill_file(f, "public", "SKILL.md") is None


def test_find_skill(tmp_path):
    _write_skill(tmp_path, "report-generation", "报告")
    skills = discover_skills(tmp_path)
    assert find_skill("report-generation", skills) is not None
    assert find_skill("nope", skills) is None


def test_parse_allowed_tools(tmp_path):
    d = tmp_path / "public" / "x"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: x\ndescription: d\nallowed-tools:\n  - bash_tool\n---\n\nbody", encoding="utf-8")
    skill = discover_skills(tmp_path)[0]
    assert skill.allowed_tools == ["bash_tool"]
