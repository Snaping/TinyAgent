"""OpenAI LLM client implementation."""
from __future__ import annotations

from typing import Any

from src.llm.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    """
    LLM client for the OpenAI API.

    Wraps LangChain's ChatOpenAI and OpenAIEmbeddings.
    """

    def __init__(
        self,
        api_key: str,
        model_name: str = "gpt-4",
        embedding_model_name: str = "text-embedding-3-small",
    ) -> None:
        """
        Args:
            api_key: OpenAI API key.
            model_name: Chat model name (e.g., 'gpt-4', 'gpt-3.5-turbo').
            embedding_model_name: Embedding model name.
        """
        if not api_key:
            raise ValueError("OpenAI API key must be provided.")
        self._api_key = api_key
        self._model_name = model_name
        self._embedding_model_name = embedding_model_name

    def get_langchain_llm(
        self,
        streaming: bool = False,
        temperature: float = 0,
    ) -> Any:
        """Return a ChatOpenAI instance."""
        from langchain.chat_models import ChatOpenAI

        return ChatOpenAI(
            model_name=self._model_name,
            openai_api_key=self._api_key,
            streaming=streaming,
            temperature=temperature,
        )

    def get_embedding_model(self) -> Any:
        """Return an OpenAIEmbeddings instance."""
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            api_key=self._api_key,
            model=self._embedding_model_name,
        )
