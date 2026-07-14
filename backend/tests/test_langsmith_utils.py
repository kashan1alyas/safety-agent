import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "langsmith_utils.py"

spec = importlib.util.spec_from_file_location("langsmith_utils", MODULE_PATH)
langsmith_utils = importlib.util.module_from_spec(spec)
spec.loader.exec_module(langsmith_utils)


def test_langsmith_is_enabled_when_api_key_is_present(monkeypatch):
    monkeypatch.setenv("LANGSMITH_API_KEY", "test-key")
    monkeypatch.delenv("LANGSMITH_TRACING", raising=False)

    assert langsmith_utils.is_langsmith_enabled() is True


def test_langsmith_is_disabled_without_api_key(monkeypatch):
    monkeypatch.delenv("LANGSMITH_API_KEY", raising=False)
    monkeypatch.delenv("LANGSMITH_TRACING", raising=False)

    assert langsmith_utils.is_langsmith_enabled() is False


def test_langsmith_config_uses_default_project_name(monkeypatch):
    monkeypatch.setenv("LANGSMITH_API_KEY", "test-key")
    monkeypatch.delenv("LANGSMITH_PROJECT", raising=False)

    config = langsmith_utils.get_langsmith_config()

    assert config["project"] == "mountain-safety-agent"
