"""
Type-safe configuration using Pydantic BaseSettings.

Replaces the old JSON-based config system with environment variable
and .env file based configuration.
"""
from __future__ import annotations

import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central configuration for TinyAgent, loaded from environment variables
    and/or a .env file.

    Usage:
        settings = Settings()  # Reads from .env and environment
        settings = Settings(env_file=".env.production")
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="TINYAGENT_",
        extra="ignore",
        case_sensitive=False,
    )

    # ─── Provider ────────────────────────────────────────────────────────
    provider: str = Field(
        default="openai",
        description="Main LLM provider: 'openai', 'azure', or 'local'.",
    )
    sub_agent_provider: str = Field(
        default="",
        description="Provider for sub-agents. Defaults to the main provider if empty.",
    )
    tool_rag_provider: str = Field(
        default="openai",
        description="Provider for ToolRAG embedding model.",
    )
    whisper_provider: str = Field(
        default="openai",
        description="Provider for Whisper transcription: 'openai' or 'local'.",
    )

    # ─── API Keys ────────────────────────────────────────────────────────
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key. Falls back to OPENAI_API_KEY env var.",
    )
    azure_api_key: str = Field(
        default="",
        description="Azure OpenAI API key. Falls back to AZURE_OPENAI_API_KEY env var.",
    )
    hf_token: str = Field(
        default="",
        description="HuggingFace token for tokenizer downloads.",
    )
    zoom_access_token: str = Field(
        default="",
        description="Zoom API access token for meeting creation.",
    )

    # ─── Main Model ──────────────────────────────────────────────────────
    model_name: str = Field(
        default="gpt-4",
        description="Main model name (OpenAI/Azure deployment name).",
    )

    # ─── Sub-Agent Model ─────────────────────────────────────────────────
    sub_agent_model_name: str = Field(
        default="",
        description="Sub-agent model name. Defaults to main model if empty.",
    )
    sub_agent_context_length: int = Field(
        default=0,
        description="Sub-agent model context length. Auto-detected for OpenAI models if 0.",
    )
    sub_agent_tokenizer: str = Field(
        default="",
        description="Sub-agent tokenizer name/path (for local models).",
    )

    # ─── Embedding Model ─────────────────────────────────────────────────
    embedding_model_name: str = Field(
        default="text-embedding-3-small",
        description="Embedding model name.",
    )

    # ─── Use ToolRAG ─────────────────────────────────────────────────────
    use_tool_rag: bool = Field(
        default=False,
        description="Enable ToolRAG for in-context example retrieval.",
    )

    # ─── Azure Configuration ─────────────────────────────────────────────
    azure_endpoint: str = Field(
        default="",
        description="Azure OpenAI endpoint URL.",
    )
    azure_api_version: str = Field(
        default="2023-12-01-preview",
        description="Azure OpenAI API version.",
    )
    azure_deployment_name: str = Field(
        default="",
        description="Azure deployment name for the main model.",
    )
    azure_sub_agent_deployment_name: str = Field(
        default="",
        description="Azure deployment name for sub-agent model.",
    )
    azure_context_length: int = Field(
        default=8192,
        description="Azure main model context length.",
    )
    azure_sub_agent_context_length: int = Field(
        default=8192,
        description="Azure sub-agent model context length.",
    )

    # ─── Local Model Configuration ───────────────────────────────────────
    local_port: int = Field(
        default=0,
        description="Port for local LLM server.",
    )
    local_model_name: str = Field(
        default="",
        description="Model name for local LLM server.",
    )
    local_context_length: int = Field(
        default=8192,
        description="Context length for local model.",
    )
    local_tokenizer: str = Field(
        default="",
        description="Tokenizer name/path for local model.",
    )
    local_sub_agent_port: int = Field(
        default=0,
        description="Port for local sub-agent LLM server.",
    )
    local_sub_agent_model_name: str = Field(
        default="",
        description="Model name for local sub-agent LLM.",
    )
    local_sub_agent_context_length: int = Field(
        default=8192,
        description="Context length for local sub-agent model.",
    )
    local_sub_agent_tokenizer: str = Field(
        default="",
        description="Tokenizer name/path for local sub-agent model.",
    )
    local_embedding_port: int = Field(
        default=0,
        description="Port for local embedding server.",
    )
    local_embedding_model_name: str = Field(
        default="",
        description="Model name for local embedding server.",
    )

    # ─── Whisper Configuration ───────────────────────────────────────────
    local_whisper_port: int = Field(
        default=0,
        description="Port for local Whisper server.",
    )

    # ─── App Enable Flags ────────────────────────────────────────────────
    calendar_enabled: bool = True
    contacts_enabled: bool = True
    files_enabled: bool = True
    mail_enabled: bool = True
    maps_enabled: bool = True
    notes_enabled: bool = True
    reminders_enabled: bool = True
    sms_enabled: bool = True
    zoom_enabled: bool = True

    # ─── Custom Instructions ─────────────────────────────────────────────
    custom_instructions: str = Field(
        default="",
        description="Custom instructions appended to the agent's system prompt.",
    )

    # ─── Config Directory ────────────────────────────────────────────────
    config_dir: str = Field(
        default="",
        description="Configuration directory path. Auto-detected if empty.",
    )

    def get_effective_provider(self) -> str:
        """Return the effective sub-agent provider, defaulting to main provider."""
        return self.sub_agent_provider if self.sub_agent_provider else self.provider

    def get_effective_openai_api_key(self) -> str:
        """Return the OpenAI API key, falling back to environment variable."""
        if self.openai_api_key:
            return self.openai_api_key
        return os.environ.get("OPENAI_API_KEY", "")

    def get_effective_azure_api_key(self) -> str:
        """Return the Azure API key, falling back to environment variable."""
        if self.azure_api_key:
            return self.azure_api_key
        return os.environ.get("AZURE_OPENAI_API_KEY", "")

    def get_effective_azure_endpoint(self) -> str:
        """Return the Azure endpoint, falling back to environment variable."""
        if self.azure_endpoint:
            return self.azure_endpoint
        return os.environ.get("AZURE_OPENAI_ENDPOINT", "")

    def get_effective_config_dir(self) -> str:
        """Return the config directory, auto-detecting based on platform if not set."""
        if self.config_dir:
            return self.config_dir
        # Cross-platform config directory
        if os.name == "nt":  # Windows
            return os.path.join(
                os.environ.get("APPDATA", os.path.expanduser("~")),
                "TinyAgent",
            )
        elif os.name == "posix":
            import platform as plat
            if plat.system() == "Darwin":
                return os.path.expanduser(
                    "~/Library/Application Support/TinyAgent"
                )
            else:
                return os.path.expanduser("~/.config/tinyagent")
        return os.path.expanduser("~/.tinyagent")

    def get_enabled_apps(self) -> set[str]:
        """Return a set of enabled app names."""
        apps = set()
        app_flags = {
            "calendar": self.calendar_enabled,
            "contacts": self.contacts_enabled,
            "files": self.files_enabled,
            "mail": self.mail_enabled,
            "maps": self.maps_enabled,
            "notes": self.notes_enabled,
            "reminders": self.reminders_enabled,
            "sms": self.sms_enabled,
            "zoom": self.zoom_enabled,
        }
        for app_name, enabled in app_flags.items():
            if enabled:
                apps.add(app_name)
        return apps
