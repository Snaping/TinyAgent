"""OpenAI LLM client."""
from __future__ import annotations

from typing import Any

from src.llm.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    """LLM client backed by the OpenAI API."""

    def __init__(
        self, api_key: str | None = None, model_name: str = "gpt-4", **_: Any
    ) -> None:
        if not api_key:
            raise ValueError("api_key must be provided for the OpenAI client")
        super().__init__(model_name=model_name, api_key=api_key)

    def get_langchain_llm(self, stream: bool = False, temperature: float = 0) -> Any:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=self.model_name,
            api_key=self.api_key,
            streaming=stream,
            temperature=temperature,
        )

    def get_embedding_model(self, model_name: str | None = None) -> Any:
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            api_key=self.api_key, model=model_name or self.model_name
        )
