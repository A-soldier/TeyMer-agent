"""配置系统测试。"""

from __future__ import annotations

from teymer.config.app_config import AppConfig, get_app_config, load_app_config, _resolve_env_vars


def test_load_config(teymer_env):
    cfg = get_app_config()
    assert isinstance(cfg, AppConfig)
    assert cfg.default_model_name() == "test-model"
    assert cfg.get_model_config("test-model").model == "gpt-4o-mini"
    assert cfg.sandbox.allow_bash is True
    assert cfg.max_recursion_limit == 100


def test_env_var_expansion():
    import os

    os.environ["TEYMER_TEST_VAR"] = "secret-value"
    raw = {"a": {"b": "$TEYMER_TEST_VAR"}, "c": ["$TEYMER_TEST_VAR"], "d": "plain"}
    out = _resolve_env_vars(raw)
    assert out["a"]["b"] == "secret-value"
    assert out["c"][0] == "secret-value"
    assert out["d"] == "plain"


def test_missing_model_raises():
    cfg = AppConfig(models=[])
    assert cfg.default_model_name() is None
    assert cfg.get_model_config("x") is None
