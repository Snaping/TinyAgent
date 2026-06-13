"""Tests for :class:`src.config.settings.Settings`.

The autouse ``_clean_env`` fixture strips any ``TINYAGENT_*`` and ``OPENAI_API_KEY``
variables so the suite is deterministic regardless of the host environment, and
every construction passes ``_env_file=None`` (or a temp file) to avoid picking up
a stray ``.env`` from the repo root.
"""
from __future__ import annotations

import os

import pytest

from src.config.enums import App, ModelType
from src.config.settings import Settings


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    for key in list(os.environ):
        if key.startswith("TINYAGENT_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)


class TestSettings:
    def test_default_values(self):
        settings = Settings(_env_file=None)
        assert settings.provider == ModelType.OPENAI
        assert settings.openai_model_name == "gpt-4"
        assert settings.calendar_enabled is True
        assert settings.zoom_enabled is False

    def test_env_file_loading(self, tmp_path):
        env_file = tmp_path / ".env"
        env_file.write_text(
            "TINYAGENT_PROVIDER=azure\n"
            "TINYAGENT_OPENAI_MODEL_NAME=gpt-from-env\n"
        )
        settings = Settings(_env_file=str(env_file))
        assert settings.provider == ModelType.AZURE
        assert settings.openai_model_name == "gpt-from-env"

    def test_env_var_override(self, monkeypatch):
        monkeypatch.setenv("TINYAGENT_OPENAI_MODEL_NAME", "gpt-override")
        settings = Settings(_env_file=None)
        assert settings.openai_model_name == "gpt-override"

    def test_get_effective_config_dir(self):
        explicit = Settings(_env_file=None, config_dir="/custom/path")
        assert explicit.get_effective_config_dir() == "/custom/path"

        default = Settings(_env_file=None, config_dir=None)
        config_dir = default.get_effective_config_dir()
        assert config_dir.endswith(os.path.join(".config", "tinyagent"))

    def test_get_effective_openai_api_key(self, monkeypatch):
        from_field = Settings(_env_file=None, openai_api_key="sk-field")
        assert from_field.get_effective_openai_api_key() == "sk-field"

        monkeypatch.setenv("OPENAI_API_KEY", "sk-env")
        fallback = Settings(_env_file=None, openai_api_key=None)
        assert fallback.get_effective_openai_api_key() == "sk-env"

    def test_get_effective_provider(self):
        settings = Settings(_env_file=None, provider=ModelType.AZURE)
        assert settings.get_effective_provider() == ModelType.AZURE

    def test_get_enabled_apps(self):
        settings = Settings(_env_file=None, mail_enabled=False, zoom_enabled=True)
        enabled = settings.get_enabled_apps()
        assert App.ZOOM in enabled
        assert App.CALENDAR in enabled
        assert App.MAIL not in enabled
