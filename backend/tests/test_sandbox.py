"""本地沙箱测试。"""

from __future__ import annotations

import pytest

from teymer.sandbox.local.local_sandbox import LocalSandbox


@pytest.fixture()
def sandbox(tmp_path):
    return LocalSandbox(tmp_path / "thread")


def test_write_and_read(sandbox):
    sandbox.write_file("/mnt/user-data/workspace/a.txt", "hello\nworld")
    assert sandbox.read_file("/mnt/user-data/workspace/a.txt") == "hello\nworld"
    assert sandbox.read_file("/mnt/user-data/workspace/a.txt", start_line=2) == "world"


def test_list_dir(sandbox):
    sandbox.write_file("/mnt/user-data/workspace/sub/b.txt", "x")
    entries = sandbox.list_dir("/mnt/user-data/workspace")
    assert "sub/b.txt" in entries


def test_glob_and_grep(sandbox):
    sandbox.write_file("/mnt/user-data/workspace/code.py", "def foo():\n    return 42\n")
    matches, _ = sandbox.glob("/mnt/user-data/workspace", "*.py")
    assert matches == ["code.py"]
    hits, _ = sandbox.grep("/mnt/user-data/workspace", "def foo", glob="*.py")
    assert len(hits) == 1 and hits[0].line_number == 1


def test_execute_command(sandbox):
    out = sandbox.execute_command("echo hello")
    assert "hello" in out


def test_str_replace_unique(sandbox):
    sandbox.write_file("/mnt/user-data/workspace/a.txt", "aaa")
    sandbox.write_file("/mnt/user-data/workspace/a.txt", "aaa".replace("aaa", "bbb"))
    assert sandbox.read_file("/mnt/user-data/workspace/a.txt") == "bbb"


def test_path_traversal_rejected(sandbox):
    with pytest.raises(ValueError):
        sandbox.write_file("/mnt/user-data/workspace/../../etc/passwd", "x")
