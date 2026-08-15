"""测试夹具：隔离的配置 + 沙箱 home 目录 + 单例重置。"""

from __future__ import annotations

import pytest

CONFIG_YAML = """\
config_version: 1
log_level: info
models:
  - name: test-model
    display_name: Test Model
    use: langchain_openai:ChatOpenAI
    model: gpt-4o-mini
    api_key: sk-test
    supports_thinking: false
tools: []
tool_groups: []
sandbox:
  use: teymer.sandbox.local.local_sandbox_provider:LocalSandboxProvider
  allow_bash: true
skills:
  enabled: true
  path: skills
  container_path: /mnt/skills
memory:
  enabled: false
  mode: middleware
  backend: sqlite
title:
  enabled: false
summarization:
  enabled: false
database:
  backend: sqlite
  sqlite_path: .teymer/state.db
scheduler:
  enabled: false
channels:
  telegram: null
auth:
  enabled: true
mcp:
  servers: {}
max_recursion_limit: 100
"""


@pytest.fixture()
def teymer_env(tmp_path, monkeypatch):
    """写入临时 config.yaml + home，重置配置/沙箱单例。"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(CONFIG_YAML, encoding="utf-8")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("TEYMER_CONFIG_PATH", str(config_file))
    monkeypatch.setenv("TEYMER_HOME", str(home))

    import teymer.config.app_config as app_config_mod
    import teymer.sandbox.sandbox_provider as provider_mod
    from teymer.runtime.checkpointer import reset_checkpointer

    app_config_mod._instance = None
    app_config_mod._instance_mtime = None
    app_config_mod._instance_path = None
    provider_mod._provider = None
    reset_checkpointer()

    yield tmp_path

    provider_mod._provider = None
