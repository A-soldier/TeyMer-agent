"""技能类型。"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

PUBLIC = "public"
CUSTOM = "custom"


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    skill_dir: Path
    skill_file: Path
    relative_path: str
    category: str
    allowed_tools: list[str] = field(default_factory=list)
    enabled: bool = True

    def content(self) -> str:
        return self.skill_file.read_text(encoding="utf-8")
