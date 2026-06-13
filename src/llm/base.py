"""Abstract LLM client and provider factory.

``BaseLLMClient.create`` dispatches to the concrete provider client based on a
:class:`~src.config.enums.ModelType` (or its string value). Concrete clients
validate their required parameters on construction and build LangChain LLM /
embedding objects lazily, so this package imports cleanly without LangChain
installed.
"""
from __future__ import annotations

import abc
from typing import Any

from src.config.enums import ModelType


class BaseLLMClient(abc.ABC):
    """Provider-agnostic handle that builds LangChain LLM/embedding objects."""

    def __init__(
        self, model_name: str | None = None, api_key: str | None = None
    ) -> None:
        self.model_name = model_name
        self.api_key = api_key

    @abc.abstractmethod
    def get_langchain_llm(self, stream: bool = False, temperature: float = 0) -> Any:
        """Return a LangChain chat/LLM object (imports LangChain lazily)."""

    @abc.abstractmethod
    def get_embedding_model(self, model_name: str | None = None) -> Any:
        """Return a LangChain embeddings object (imports LangChain lazily)."""

    @classmethod
    def create(cls, model_type: ModelType | str, **kwargs: Any) -> "BaseLLMClient":
        """Build the client for ``model_type``.

        Raises:
            ValueError: if ``model_type`` is not a known provider.
        """
        if isinstance(model_type, str):
            try:
                model_type = ModelType(model_type)
            except ValueError as exc:
                raise ValueError(f"Unknown model type: {model_type!r}") from exc
        elif not isinstance(model_type, ModelType):
            raise ValueError(f"Unknown model type: {model_type!r}")

        from src.llm.azure_client import AzureClient
        from src.llm.local_client import LocalClient
        from src.llm.openai_client import OpenAIClient

        mapping: dict[ModelType, type[BaseLLMClient]] = {
            ModelType.OPENAI: OpenAIClient,
            ModelType.AZURE: AzureClient,
            ModelType.LOCAL: LocalClient,
        }
        try:
            client_cls = mapping[model_type]
        except KeyError as exc:
            raise ValueError(f"Unknown model type: {model_type!r}") from exc
        return client_cls(**kwargs)
