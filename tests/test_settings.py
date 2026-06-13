"""Tests for Pydantic Settings."""
import os
import pytest


class TestSettings:
    """Test the Settings configuration model."""

    def test_default_values(self):
        """Test that defaults are set correctly."""
        from src.config.settings import Settings

        # Clear any env vars that might interfere
        env_backup = {}
        for key in list(os.environ.keys()):
            if key.startswith("TINYAGENT_"):
                env_backup[key] = os.environ.pop(key)

        try:
            settings = Settings(_env_file=None)
            assert settings.provider == "openai"
            assert settings.model_name == "gpt-4"
            assert settings.calendar_enabled is True
            assert settings.mail_enabled is True
            assert settings.use_tool_rag is False
            assert settings.embedding_model_name == "text-embedding-3-small"
            assert settings.azure_api_version == "2023-12-01-preview"
        finally:
            os.environ.update(env_backup)

    def test_env_var_override(self):
        """Test that environment variables override defaults."""
        from src.config.settings import Settings

        os.environ["TINYAGENT_PROVIDER"] = "azure"
        os.environ["TINYAGENT_MODEL_NAME"] = "my-gpt4"
        try:
            settings = Settings(_env_file=None)
            assert settings.provider == "azure"
            assert settings.model_name == "my-gpt4"
        finally:
            os.environ.pop("TINYAGENT_PROVIDER", None)
            os.environ.pop("TINYAGENT_MODEL_NAME", None)

    def test_get_effective_provider(self):
        """Test effective provider resolution."""
        from src.config.settings import Settings

        settings = Settings(provider="openai", sub_agent_provider="", _env_file=None)
        assert settings.get_effective_provider() == "openai"

        settings = Settings(provider="openai", sub_agent_provider="azure", _env_file=None)
        assert settings.get_effective_provider() == "azure"

    def test_get_enabled_apps(self):
        """Test enabled apps set."""
        from src.config.settings import Settings

        settings = Settings(
            calendar_enabled=True,
            contacts_enabled=False,
            mail_enabled=True,
            sms_enabled=False,
            _env_file=None,
        )
        apps = settings.get_enabled_apps()
        assert "calendar" in apps
        assert "mail" in apps
        assert "contacts" not in apps
        assert "sms" not in apps

    def test_get_effective_openai_api_key(self):
        """Test API key fallback to env var."""
        from src.config.settings import Settings

        settings = Settings(openai_api_key="explicit-key", _env_file=None)
        assert settings.get_effective_openai_api_key() == "explicit-key"

        os.environ["OPENAI_API_KEY"] = "env-key"
        try:
            settings = Settings(openai_api_key="", _env_file=None)
            assert settings.get_effective_openai_api_key() == "env-key"
        finally:
            os.environ.pop("OPENAI_API_KEY", None)

    def test_get_effective_config_dir(self):
        """Test config directory auto-detection."""
        from src.config.settings import Settings

        settings = Settings(config_dir="/custom/path", _env_file=None)
        assert settings.get_effective_config_dir() == "/custom/path"

        settings = Settings(config_dir="", _env_file=None)
        config_dir = settings.get_effective_config_dir()
        assert len(config_dir) > 0  # Should auto-detect

    def test_env_file_loading(self, tmp_path):
        """Test loading from a .env file."""
        from src.config.settings import Settings

        env_file = tmp_path / ".env"
        env_file.write_text(
            "TINYAGENT_PROVIDER=local\n"
            "TINYAGENT_MODEL_NAME=llama-2\n"
            "TINYAGENT_LOCAL_PORT=8080\n"
        )

        settings = Settings(_env_file=str(env_file))
        assert settings.provider == "local"
        assert settings.model_name == "llama-2"
        assert settings.local_port == 8080
