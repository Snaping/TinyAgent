"""Azure OpenAI LLM client."""
from __future__ import annotations

from typing import Any

from src.llm.base import BaseLLMClient


class AzureClient(BaseLLMClient):
    """LLM client backed by Azure OpenAI deployments."""

    def __init__(
        self,
        api_key: str | None = None,
        endpoint: str | None = None,
        api_version: str | None = None,
        deployment: str | None = None,
        embedding_deployment: str | None = None,
        model_name: str | None = None,
        **_: Any,
    ) -> None:
        missing = [
            field
            for field, value in (
                ("api_key", api_key),
                ("endpoint", endpoint),
                ("api_version", api_version),
                ("deployment", deployment),
            )
            if not value
        ]
        if missing:
            raise ValueError(
                "Azure client requires: " + ", ".join(missing)
            )
        super().__init__(model_name=model_name, api_key=api_key)
        self.endpoint = endpoint
        self.api_version = api_version
        self.deployment = deployment
        self.embedding_deployment = embedding_deployment

    def get_langchain_llm(self, stream: bool = False, temperature: float = 0) -> Any:
        from langchain_openai import AzureChatOpenAI

        return AzureChatOpenAI(
            api_key=self.api_key,
            api_version=self.api_version,
            azure_endpoint=self.endpoint,
            azure_deployment=self.deployment,
            streaming=stream,
            temperature=temperature,
        )

    def get_embedding_model(self, model_name: str | None = None) -> Any:
        from langchain_openai import AzureOpenAIEmbeddings

        return AzureOpenAIEmbeddings(
            api_key=self.api_key,
            api_version=self.api_version,
            azure_endpoint=self.endpoint,
            azure_deployment=self.embedding_deployment,
            model=model_name or self.model_name,
        )
