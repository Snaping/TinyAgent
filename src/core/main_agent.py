"""The main agent: a thin, typed front-end over the legacy LLMCompiler pipeline.

:class:`MainAgent` is constructed from typed :class:`~src.config.settings.Settings`
and, on :meth:`run`, lazily builds the legacy ``TinyAgent`` (LLMCompiler)
pipeline and delegates to it. Every heavy / LangChain / torch import is performed
inside :meth:`run` / :meth:`_build_legacy_config` so importing this module stays
cheap and dependency-free.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from src.config.enums import AgentType
from src.core.base_agent import BaseAgent

if TYPE_CHECKING:
    from src.config.settings import Settings


class MainAgent(BaseAgent):
    """Typed entrypoint that delegates to the legacy LLMCompiler pipeline."""

    agent_type = AgentType.MAIN

    def __init__(
        self,
        settings: "Settings | None" = None,
        custom_instructions: str | None = None,
    ) -> None:
        if custom_instructions is None and settings is not None:
            custom_instructions = settings.custom_instructions
        super().__init__(custom_instructions=custom_instructions)
        self.settings = settings

    async def run(self, query: str) -> str:
        """Build the legacy pipeline (lazily) and run ``query`` through it."""
        from src.tiny_agent.tiny_agent import TinyAgent

        config = self._build_legacy_config()
        agent = TinyAgent(config)
        return await agent.arun(query)

    def _build_legacy_config(self) -> Any:
        """Translate :class:`Settings` into a legacy ``TinyAgentConfig``.

        Imports the legacy (torch-importing) config/model modules lazily so this
        module remains import-light.
        """
        if self.settings is None:
            raise ValueError(
                "MainAgent requires Settings to build the legacy pipeline"
            )

        from src.tiny_agent.config import (
            DEFAULT_EMBEDDING_CONTEXT_LENGTH,
            DEFAULT_OPENAI_EMBEDDING_MODEL,
            OPENAI_MODELS,
        )
        from src.tiny_agent.models import (
            App as LegacyApp,
            ModelConfig,
            ModelType as LegacyModelType,
            TinyAgentConfig,
            WhisperConfig,
        )

        settings = self.settings

        def build_model_config(
            provider: Any,
            model_name: str | None,
            is_embedding: bool = False,
        ) -> ModelConfig:
            model_type = LegacyModelType(provider.value)
            tokenizer = None
            context_length = DEFAULT_EMBEDDING_CONTEXT_LENGTH
            port = None

            if model_type == LegacyModelType.OPENAI:
                api_key = settings.get_effective_openai_api_key()
                if is_embedding:
                    model_name = DEFAULT_OPENAI_EMBEDDING_MODEL
                else:
                    from tiktoken import encoding_name_for_model, get_encoding

                    tokenizer = get_encoding(
                        encoding_name_for_model("gpt-3.5-turbo")
                    )
                    context_length = OPENAI_MODELS.get(model_name, 8192)
            elif model_type == LegacyModelType.AZURE:
                api_key = settings.azure_api_key
                if not is_embedding:
                    from tiktoken import encoding_name_for_model, get_encoding

                    tokenizer = get_encoding(
                        encoding_name_for_model("gpt-3.5-turbo")
                    )
                    context_length = settings.azure_ctx_len or context_length
            elif model_type == LegacyModelType.LOCAL:
                api_key = "lm-studio"
                port = settings.local_port
                context_length = settings.local_ctx_len or context_length
                if not is_embedding:
                    from transformers import AutoTokenizer

                    tokenizer = AutoTokenizer.from_pretrained(
                        settings.local_tokenizer_name_or_path,
                        use_fast=True,
                        token=settings.hf_token,
                    )
            else:  # pragma: no cover - guarded by enum
                raise ValueError(f"Invalid model type: {provider!r}")

            return ModelConfig(
                api_key=api_key,
                context_length=context_length,
                model_name=model_name,
                model_type=model_type,
                tokenizer=tokenizer,
                port=port,
            )

        # Main (LLMCompiler) model.
        if settings.provider.value == "openai":
            main_model_name = settings.openai_model_name
        elif settings.provider.value == "azure":
            main_model_name = settings.azure_deployment_name
        else:
            main_model_name = settings.local_model_name
        llmcompiler_config = build_model_config(settings.provider, main_model_name)

        # Sub-agent model.
        if settings.sub_agent_provider.value == "openai":
            sub_model_name = (
                settings.openai_sub_agent_model_name or settings.openai_model_name
            )
        elif settings.sub_agent_provider.value == "azure":
            sub_model_name = (
                settings.azure_sub_agent_deployment_name
                or settings.azure_deployment_name
            )
        else:
            sub_model_name = settings.local_model_name
        sub_agent_config = build_model_config(
            settings.sub_agent_provider, sub_model_name
        )

        # Embedding model (only when ToolRAG is enabled).
        embedding_model_config = None
        if settings.use_tool_rag:
            embedding_provider = settings.embedding_provider or settings.provider
            if embedding_provider.value == "azure":
                embedding_name = settings.azure_embedding_deployment_name
            elif embedding_provider.value == "local":
                embedding_name = settings.local_model_name
            else:
                embedding_name = DEFAULT_OPENAI_EMBEDDING_MODEL
            embedding_model_config = build_model_config(
                embedding_provider, embedding_name, is_embedding=True
            )

        whisper_config = WhisperConfig(
            provider=LegacyModelType(settings.provider.value),
            api_key=settings.get_effective_openai_api_key(),
            port=settings.local_port,
        )

        apps = {LegacyApp(app.value) for app in settings.get_enabled_apps()}

        return TinyAgentConfig(
            apps=apps,
            custom_instructions=settings.custom_instructions,
            llmcompiler_config=llmcompiler_config,
            sub_agent_config=sub_agent_config,
            embedding_model_config=embedding_model_config,
            azure_api_version=settings.azure_api_version,
            azure_endpoint=settings.azure_endpoint,
            hf_token=settings.hf_token,
            zoom_access_token=settings.zoom_access_token,
            whisper_config=whisper_config,
        )
