"""Azure OpenAI LLM client implementation."""
from __future__ import annotations

from typing import Any

from src.llm.base import BaseLLMClient


class AzureClient(BaseLLMClient):
    """
    LLM client for the Azure OpenAI Service.

    Wraps LangChain's AzureChatOpenAI and AzureOpenAIEmbeddings.
    """

    def __init__(
        self,
        api_key: str,
        endpoint: str,
        api_version: str,
        deployment_name: str,
        embedding_deployment_name: str = "",
        embedding_model_name: str = "text-embedding-3-small",
    ) -> None:
        """
        Args:
            api_key: Azure OpenAI API key.
            endpoint: Azure endpoint URL.
            api_version: Azure API version (e.g., '2023-12-01-preview').
            deployment_name: Azure deployment name for chat model.
            embedding_deployment_name: Azure deployment name for embeddings.
                Defaults to deployment_name if not specified.
            embedding_model_name: Embedding model name.
        """
        if not api_key:
            raise ValueError("Azure API key must be provided.")
        if not endpoint:
            raise ValueError("Azure endpoint must be provided.")
        if not api_version:
            raise ValueError("Azure API version must be provided.")
        if not deployment_name:
            raise ValueError("Azure deployment name must be provided.")

        self._api_key = api_key
        self._endpoint = endpoint
        self._api_version = api_version
        self._deployment_name = deployment_name
        self._embedding_deployment_name = (
            embedding_deployment_name or deployment_name
        )
        self._embedding_model_name = embedding_model_name

    def get_langchain_llm(
        self,
        streaming: bool = False,
        temperature: float = 0,
    ) -> Any:
        """Return an AzureChatOpenAI instance."""
        from langchain.chat_models import AzureChatOpenAI

        return AzureChatOpenAI(
            api_key=self._api_key,
            api_version=self._api_version,
            azure_endpoint=self._endpoint,
            azure_deployment=self._deployment_name,
            streaming=streaming,
        )

    def get_embedding_model(self) -> Any:
        """Return an AzureOpenAIEmbeddings instance."""
        from langchain_openai import AzureOpenAIEmbeddings

        return AzureOpenAIEmbeddings(
            api_key=self._api_key,
            api_version=self._api_version,
            azure_endpoint=self._endpoint,
            azure_deployment=self._embedding_deployment_name,
            model=self._embedding_model_name,
        )
