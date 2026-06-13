"""Abstract base class for LLM clients."""
from __future__ import annotations

import abc
from typing import Any, Optional, Union


class BaseLLMClient(abc.ABC):
    """
    Abstract base class for LLM API clients.

    Each implementation wraps a specific API provider (OpenAI, Azure, Local)
    and provides:
      - A LangChain chat model (for the LLMCompiler planner/joinner)
      - A LangChain embedding model (for ToolRAG)

    This abstraction allows the framework to switch between providers
    without changing the calling code.
    """

    @abc.abstractmethod
    def get_langchain_llm(
        self,
        streaming: bool = False,
        temperature: float = 0,
    ) -> Any:
        """
        Return a LangChain-compatible chat model instance.

        Args:
            streaming: Whether to enable streaming output.
            temperature: Sampling temperature (0 = deterministic).

        Returns:
            A LangChain BaseChatModel or BaseLLM instance.
        """
        ...

    @abc.abstractmethod
    def get_embedding_model(self) -> Any:
        """
        Return a LangChain-compatible embedding model instance.

        Returns:
            A LangChain Embeddings instance (OpenAIEmbeddings,
            AzureOpenAIEmbeddings, or HuggingFaceEmbeddings).
        """
        ...

    @staticmethod
    def from_settings(
        provider: str,
        **kwargs: Any,
    ) -> "BaseLLMClient":
        """
        Factory method to create the appropriate client from settings.

        Args:
            provider: One of 'openai', 'azure', 'local'.
            **kwargs: Provider-specific configuration.

        Returns:
            An instantiated BaseLLMClient subclass.
        """
        from src.llm.openai_client import OpenAIClient
        from src.llm.azure_client import AzureClient
        from src.llm.local_client import LocalClient

        if provider == "openai":
            return OpenAIClient(**kwargs)
        elif provider == "azure":
            return AzureClient(**kwargs)
        elif provider in ("local", "vllm"):
            return LocalClient(**kwargs)
        else:
            raise ValueError(f"Unknown provider: {provider}")
