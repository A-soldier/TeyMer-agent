"""本地文件系统沙箱 。

每个会话一个独立根目录，映射虚拟路径 ``/mnt/user-data/*`` 与 ``/mnt/skills``。
"""

from __future__ import annotations

import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

from teymer.sandbox.sandbox import GrepMatch, Sandbox

# 虚拟路径 → 根目录内相对路径
_WORKSPACE = "/mnt/user-data/workspace"
_UPLOADS = "/mnt/user-data/uploads"
_OUTPUTS = "/mnt/user-data/outputs"
_SKILLS = "/mnt/skills"

_MAX_OUTPUT_BYTES = 100_000


class LocalSandbox(Sandbox):
    def __init__(self, root_dir: str | os.PathLike, skills_dir: str | os.PathLike | None = None):
        self.root = Path(root_dir)
        self.workspace = self.root / "workspace"
        self.uploads = self.root / "uploads"
        self.outputs = self.root / "outputs"
        for d in (self.workspace, self.uploads, self.outputs):
            d.mkdir(parents=True, exist_ok=True)
        self.skills_dir = Path(skills_dir) if skills_dir else None

    # —— 路径映射与安全校验 ——
    def _resolve(self, path: str) -> Path:
        """把沙箱虚拟路径（POSIX 语义）映射为宿主机真实路径，并拒绝目录穿越。"""
        p = PurePosixPath(path)
        parts = p.parts
        if not parts:
            raise ValueError(f"非法路径：{path!r}")
        if p.is_absolute():
            if len(parts) >= 3 and parts[1] == "mnt":
                if parts[2] == "user-data":
                    if len(parts) >= 4 and parts[3] == "workspace":
                        return self._join(self.workspace, Path(*parts[4:]))
                    if len(parts) >= 4 and parts[3] == "uploads":
                        return self._join(self.uploads, Path(*parts[4:]))
                    if len(parts) >= 4 and parts[3] == "outputs":
                        return self._join(self.outputs, Path(*parts[4:]))
                    return self._join(self.root, Path(*parts[3:]))
                if parts[2] == "skills":
                    if self.skills_dir is None:
                        raise ValueError("未挂载技能目录")
                    return self._join(self.skills_dir, Path(*parts[3:]))
            raise ValueError(f"越界路径：{path!r}")
        # 相对路径默认基于 workspace
        return self._join(self.workspace, Path(*parts))

    @staticmethod
    def _join(base: Path, sub: Path) -> Path:
        result = (base / sub).resolve()
        base_resolved = base.resolve()
        if not (result == base_resolved or base_resolved in result.parents):
            raise ValueError(f"目录穿越被拒绝：{sub}")
        return result

    def _read_bytes(self, path: str) -> bytes:
        return self._resolve(path).read_bytes()

    # —— Sandbox 接口 ——
    def _translate_paths(self, command: str) -> str:
        """把技能脚本里的 /mnt/... 虚拟路径翻译成宿主机真实路径（Windows shell 无法解析 /mnt/...）。"""
        if self.skills_dir is not None:
            command = command.replace("/mnt/skills", str(self.skills_dir))
        command = command.replace("/mnt/user-data/workspace", str(self.workspace))
        command = command.replace("/mnt/user-data/uploads", str(self.uploads))
        command = command.replace("/mnt/user-data/outputs", str(self.outputs))
        return command

    def execute_command(self, command: str, env: dict[str, str] | None = None, timeout: float | None = None) -> str:
        command = self._translate_paths(command)
        full_env = {**os.environ, **(env or {})}
        # 让 sandbox 里的 `python` 指向后端 venv 的 Python（含已安装的依赖）
        full_env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + full_env.get("PATH", "")
        try:
            proc = subprocess.run(
                command,
                shell=True,
                cwd=str(self.workspace),
                env=full_env,
                capture_output=True,
                timeout=timeout or 60.0,
                text=True,
                errors="replace",
            )
        except subprocess.TimeoutExpired as exc:
            return f"命令超时（>{timeout or 60}s）：{command}\n" + (exc.stdout or "")
        out = (proc.stdout or "") + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")
        if len(out) > _MAX_OUTPUT_BYTES:
            out = out[:_MAX_OUTPUT_BYTES] + "\n…（输出已截断）"
        return out.strip() or "(无输出)"

    def read_file(self, path: str, start_line: int | None = None, end_line: int | None = None) -> str:
        text = self._read_bytes(path).decode("utf-8", errors="replace")
        lines = text.splitlines()
        if start_line is None and end_line is None:
            return text
        start = (start_line or 1) - 1
        end = end_line if end_line else len(lines)
        return "\n".join(lines[start:end])

    def download_file(self, path: str) -> bytes:
        return self._read_bytes(path)

    def list_dir(self, path: str, max_depth: int = 2) -> list[str]:
        base = self._resolve(path)
        if not base.exists():
            return []
        result: list[str] = []
        for root, dirs, files in os.walk(base):
            depth = len(Path(root).relative_to(base).parts)
            if depth >= max_depth:
                dirs[:] = []
            for name in sorted(dirs + files):
                full = Path(root) / name
                result.append(str(full.relative_to(base)).replace(os.sep, "/"))
        return result

    def write_file(self, path: str, content: str, append: bool = False) -> None:
        target = self._resolve(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        mode = "a" if append else "w"
        # newline="\n" 保持 POSIX 语义，避免 Windows 写入 \r\n
        with target.open(mode, encoding="utf-8", newline="\n") as f:
            f.write(content)

    def update_file(self, path: str, content: bytes) -> None:
        target = self._resolve(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    def glob(self, path: str, pattern: str, *, include_dirs: bool = False, max_results: int = 200) -> tuple[list[str], bool]:
        base = self._resolve(path)
        if not base.exists():
            return [], False
        matches: list[str] = []
        truncated = False
        for p in base.rglob(pattern):
            if not include_dirs and p.is_dir():
                continue
            matches.append(str(p.relative_to(base)).replace(os.sep, "/"))
            if len(matches) >= max_results:
                truncated = True
                break
        return matches, truncated

    def grep(
        self,
        path: str,
        pattern: str,
        *,
        glob: str | None = None,
        literal: bool = False,
        case_sensitive: bool = False,
        max_results: int = 100,
    ) -> tuple[list[GrepMatch], bool]:
        base = self._resolve(path)
        if not base.exists():
            return [], False
        flags = 0 if case_sensitive else re.IGNORECASE
        if literal:
            pat = re.compile(re.escape(pattern), flags)
        else:
            pat = re.compile(pattern, flags)
        matches: list[GrepMatch] = []
        truncated = False
        files = base.rglob(glob or "*")
        for f in files:
            if not f.is_file():
                continue
            try:
                for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if pat.search(line):
                        matches.append(GrepMatch(str(f.relative_to(base)).replace(os.sep, "/"), i, line[:200]))
                        if len(matches) >= max_results:
                            truncated = True
                            break
            except (OSError, UnicodeDecodeError):
                continue
            if truncated:
                break
        return matches, truncated
