"""远程沙箱 provider（Docker / E2B / AIO）—— 配置门控适配器。

每个 provider 都在首次 acquire 时懒加载对应 SDK；缺少 SDK 或凭据时抛出清晰错误。
文件类方法由 ``RemoteSandbox`` 基类通过 ``execute_command`` 统一实现。
"""

from __future__ import annotations

import base64
from pathlib import Path

from teymer.sandbox.sandbox import GrepMatch, Sandbox
from teymer.sandbox.sandbox_provider import SandboxProvider


class RemoteSandbox(Sandbox):
    """以 execute_command 为基础，实现其余文件方法。"""

    # —— 子类只实现 execute_command ——
    def read_file(self, path: str, start_line: int | None = None, end_line: int | None = None) -> str:
        cmd = f"cat {path}"
        if start_line or end_line:
            sed = f"sed -n '{start_line or 1},{end_line or '$'}p' {path}"
            cmd = sed
        return self.execute_command(cmd)

    def download_file(self, path: str) -> bytes:
        out = self.execute_command(f"base64 {path}")
        return base64.b64decode(out.strip())

    def list_dir(self, path: str, max_depth: int = 2) -> list[str]:
        out = self.execute_command(f"find {path} -maxdepth {max_depth} -mindepth 1 | sort")
        return [l for l in out.splitlines() if l.strip()]

    def write_file(self, path: str, content: str, append: bool = False) -> None:
        encoded = base64.b64encode(content.encode()).decode()
        op = ">>" if append else ">"
        self.execute_command(f"mkdir -p $(dirname {path}) && echo {encoded} | base64 -d {op} {path}")

    def update_file(self, path: str, content: bytes) -> None:
        encoded = base64.b64encode(content).decode()
        self.execute_command(f"mkdir -p $(dirname {path}) && echo {encoded} | base64 -d > {path}")

    def glob(self, path: str, pattern: str, *, include_dirs: bool = False, max_results: int = 200) -> tuple[list[str], bool]:
        out = self.execute_command(f"find {path} -name '{pattern}' | head -n {max_results}")
        return out.splitlines(), False

    def grep(self, path: str, pattern: str, *, glob: str | None = None, literal: bool = False, case_sensitive: bool = False, max_results: int = 100) -> tuple[list[GrepMatch], bool]:
        flags = "" if case_sensitive else "-i "
        out = self.execute_command(f"grep -rn {flags}'{pattern}' {path} | head -n {max_results}")
        matches = []
        for line in out.splitlines():
            parts = line.split(":", 2)
            if len(parts) == 3:
                matches.append(GrepMatch(parts[0], int(parts[1]), parts[2][:200]))
        return matches, False


class DockerSandbox(RemoteSandbox):
    def __init__(self, container_id: str):
        self.container_id = container_id
        import docker

        self._client = docker.from_env()

    def execute_command(self, command: str, env: dict[str, str] | None = None, timeout: float | None = None) -> str:
        result = self._client.containers.get(self.container_id).exec_run(command, environment=env or {}, demux=True)
        return result.output[0].decode(errors="replace") if result.output[0] else ""


class DockerSandboxProvider(SandboxProvider):
    def __init__(self):
        self._sandboxes: dict[str, DockerSandbox] = {}

    def acquire(self, thread_id: str, *, user_id: str | None = None) -> str:
        import docker

        client = docker.from_env()
        try:
            container = client.containers.run("python:3.12-slim", "sleep infinity", detach=True, remove=True)
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(f"无法启动 Docker 沙箱（请确认 Docker 可用并已拉取镜像）：{exc}") from exc
        self._sandboxes[thread_id] = DockerSandbox(container.id)
        return thread_id

    def get(self, sandbox_id: str) -> Sandbox | None:
        return self._sandboxes.get(sandbox_id)

    def release(self, sandbox_id: str) -> None:
        sb = self._sandboxes.pop(sandbox_id, None)
        if sb is not None:
            try:
                sb._client.containers.get(sb.container_id).stop()  # noqa: SLF001
            except Exception:
                pass

    def reset(self) -> None:
        self._sandboxes.clear()


class E2BSandbox(RemoteSandbox):
    def __init__(self, sandbox):
        self._sb = sandbox

    def execute_command(self, command: str, env: dict[str, str] | None = None, timeout: float | None = None) -> str:
        exec = self._sb.commands.run(command, timeout=timeout or 60.0)
        return (exec.stdout or "") + (exec.stderr or "")


class E2BSandboxProvider(SandboxProvider):
    def __init__(self):
        self._sandboxes: dict[str, E2BSandbox] = {}

    def acquire(self, thread_id: str, *, user_id: str | None = None) -> str:
        try:
            from e2b_code_interpreter import Sandbox as E2B
        except ImportError as exc:
            raise RuntimeError("未安装 e2b-code-interpreter，请 pip install e2b-code-interpreter") from exc
        self._sandboxes[thread_id] = E2BSandbox(E2B())
        return thread_id

    def get(self, sandbox_id: str) -> Sandbox | None:
        return self._sandboxes.get(sandbox_id)

    def release(self, sandbox_id: str) -> None:
        sb = self._sandboxes.pop(sandbox_id, None)
        if sb is not None:
            try:
                sb._sb.close()  # noqa: SLF001
            except Exception:
                pass

    def reset(self) -> None:
        self._sandboxes.clear()


class AioSandbox(RemoteSandbox):
    def __init__(self, sandbox):
        self._sb = sandbox

    def execute_command(self, command: str, env: dict[str, str] | None = None, timeout: float | None = None) -> str:
        return self._sb.run_cmd(command)


class AioSandboxProvider(SandboxProvider):
    def __init__(self):
        self._sandboxes: dict[str, AioSandbox] = {}

    def acquire(self, thread_id: str, *, user_id: str | None = None) -> str:
        try:
            from agent_sandbox import Sandbox as AIO
        except ImportError as exc:
            raise RuntimeError("未安装 agent-sandbox，请 pip install agent-sandbox") from exc
        self._sandboxes[thread_id] = AioSandbox(AIO())
        return thread_id

    def get(self, sandbox_id: str) -> Sandbox | None:
        return self._sandboxes.get(sandbox_id)

    def release(self, sandbox_id: str) -> None:
        self._sandboxes.pop(sandbox_id, None)

    def reset(self) -> None:
        self._sandboxes.clear()
