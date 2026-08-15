"""沙箱抽象接口 —— （保留 8 个核心方法）。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class GrepMatch:
    """grep 命中的一行。"""

    path: str
    line_number: int
    line: str


class Sandbox(ABC):
    """隔离执行环境抽象。每个会话（thread）拥有一个独立沙箱。"""

    @abstractmethod
    def execute_command(self, command: str, env: dict[str, str] | None = None, timeout: float | None = None) -> str:
        """执行 shell 命令并返回 stdout/stderr。"""

    @abstractmethod
    def read_file(self, path: str, start_line: int | None = None, end_line: int | None = None) -> str:
        """按行读取文件（UTF-8 文本）。"""

    @abstractmethod
    def download_file(self, path: str) -> bytes:
        """读取文件原始字节。"""

    @abstractmethod
    def list_dir(self, path: str, max_depth: int = 2) -> list[str]:
        """列出目录内容（相对路径）。"""

    @abstractmethod
    def write_file(self, path: str, content: str, append: bool = False) -> None:
        """写入文本文件。"""

    @abstractmethod
    def glob(self, path: str, pattern: str, *, include_dirs: bool = False, max_results: int = 200) -> tuple[list[str], bool]:
        """按 glob 模式匹配文件，返回 (结果列表, 是否被截断)。"""

    @abstractmethod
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
        """在文件内容中搜索，返回 (命中列表, 是否被截断)。"""

    @abstractmethod
    def update_file(self, path: str, content: bytes) -> None:
        """以原始字节覆盖写入文件。"""
