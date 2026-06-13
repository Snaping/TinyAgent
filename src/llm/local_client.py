"""Local (OpenAI-compatible server) LLM client.

Supports two LLM modes — a chat endpoint (default) and a vLLM completion
endpoint (``is_vllm=True``) — and two embedding modes — an in-process
HuggingFace/SentenceTransformer model (no ``port``) or a remote
OpenAI-compatible embeddings server (``port`` set).
"""
from __future__ import annotations

from typing import Any

from src.llm.base import BaseLLMClient

DEFAULT_SAFE_CONTEXT_LENGTH = 512
DEFAULT_SENTENCE_TRANSFORMER_BATCH_SIZE = 128


class LocalClient(BaseLLMClient):
    """LLM client backed by a local OpenAI-compatible server or HF model."""

    def __init__(
        self,
        model_name: str | None = None,
        port: int | None = None,
        api_key: str = "EMPTY",
        is_vllm: bool = False,
        context_length: int | None = None,
        **_: Any,
    ) -> None:
        if not model_name:
            raise ValueError("model_name must be provided for the local client")
        super().__init__(model_name=model_name, api_key=api_key)
        self.port = port
        self.is_vllm = is_vllm
        self.context_length = context_length

    @property
    def base_url(self) -> str:
        return f"http://localhost:{self.port}/v1"

    def get_langchain_llm(self, stream: bool = False, temperature: float = 0) -> Any:
        if self.port is None:
            raise ValueError("port must be provided to serve a local LLM")
        if self.is_vllm:
            from langchain_openai import OpenAI

            return OpenAI(
                openai_api_base=self.base_url,
                model_name=self.model_name,
                temperature=temperature,
                max_retries=1,
                streaming=stream,
            )
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.model_name,
            temperature=temperature,
            max_retries=1,
            streaming=stream,
        )

    def get_embedding_model(self, model_name: str | None = None) -> Any:
        name = model_name or self.model_name
        if self.port is None:
            # In-process embeddings via SentenceTransformer / HuggingFace.
            from langchain_community.embeddings import HuggingFaceEmbeddings

            return HuggingFaceEmbeddings(
                model_name=name,
                encode_kwargs={
                    "batch_size": DEFAULT_SENTENCE_TRANSFORMER_BATCH_SIZE
                },
            )
        # Remote OpenAI-compatible embeddings server.
        from langchain_openai import OpenAIEmbeddings

        context_length = self.context_length or DEFAULT_SAFE_CONTEXT_LENGTH
        return OpenAIEmbeddings(
            api_key=self.api_key,
            base_url=self.base_url,
            model=name,
            embedding_ctx_length=context_length - 1,
            tiktoken_enabled=False,
            tiktoken_model_name=name,
        )
