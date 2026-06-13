"""Type-safe configuration for TinyAgent.

Replaces the previous untyped JSON-dict loading (``src/tiny_agent/config.py``)
with a Pydantic ``BaseSettings`` model that reads from environment variables and
an optional ``.env`` file. All configuration is validated and typed.

Environment variables use the ``TINYAGENT_`` prefix, e.g. ``TINYAGENT_PROVIDER``
maps to :attr:`Settings.provider`. The :meth:`Settings.get_effective_openai_api_key`
helper additionally honours the conventional unprefixed ``OPENAI_API_KEY``.
"""
from __future__ import annotations

import os

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.config.enums import App, ModelType


class Settings(BaseSettings):
    """Validated, environment-driven configuration for TinyAgent."""

    model_config = SettingsConfigDict(
        env_prefix="TINYAGENT_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Providers ---
    provider: ModelType = ModelType.OPENAI
    sub_agent_provider: ModelType = ModelType.OPENAI
    embedding_provider: ModelType | None = None

    # --- OpenAI ---
    openai_api_key: str | None = None
    openai_model_name: str = "gpt-4"
    openai_sub_agent_model_name: str | None = None

    # --- Azure ---
    azure_api_key: str | None = None
    azure_endpoint: str | None = None
    azure_api_version: str | None = None
    azure_deployment_name: str | None = None
    azure_sub_agent_deployment_name: str | None = None
    azure_embedding_deployment_name: str | None = None
    azure_ctx_len: int | None = None

    # --- Local (OpenAI-compatible server, e.g. LMStudio / llama.cpp / vLLM) ---
    local_model_name: str | None = None
    local_port: int | None = None
    local_ctx_len: int | None = None
    local_tokenizer_name_or_path: str | None = None
    local_is_vllm: bool = False

    # --- ToolRAG ---
    use_tool_rag: bool = False

    # --- Misc ---
    custom_instructions: str | None = None
    config_dir: str | None = None
    zoom_access_token: str | None = None
    hf_token: str | None = None

    # --- Per-app enablement (field names follow ``{App.value}_enabled``) ---
    calendar_enabled: bool = True
    contacts_enabled: bool = True
    files_enabled: bool = True
    mail_enabled: bool = True
    maps_enabled: bool = True
    notes_enabled: bool = True
    reminders_enabled: bool = True
    sms_enabled: bool = True
    zoom_enabled: bool = False

    # --- Effective-value helpers ---

    def get_effective_provider(self) -> ModelType:
        """Return the configured main-agent provider."""
        return self.provider

    def get_effective_openai_api_key(self) -> str | None:
        """Return the OpenAI key from settings, falling back to ``OPENAI_API_KEY``."""
        return self.openai_api_key or os.environ.get("OPENAI_API_KEY")

    def get_effective_config_dir(self) -> str:
        """Return the config directory.

        Defaults to a cross-platform ``~/.config/tinyagent`` location instead of
        the previous MacOS-only ``~/Library/Application Support`` path.
        """
        if self.config_dir:
            return self.config_dir
        return os.path.join(os.path.expanduser("~"), ".config", "tinyagent")

    def get_enabled_apps(self) -> set[App]:
        """Return the set of :class:`App` values that are enabled."""
        return {
            app for app in App if getattr(self, f"{app.value}_enabled", False)
        }
