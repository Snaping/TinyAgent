"""Local LLM client implementation (LM Studio, vLLM, etc.)."""
from __future__ import annotations

from typing import Any

from src.llm.base import BaseLLMClient


class LocalClient(BaseLLMClient):
    """
    LLM client for local model servers (LM Studio, vLLM, Ollama, etc.).

    These servers typically expose an OpenAI-compatible API at localhost.
    Wraps LangChain's ChatOpenAI (pointed at local endpoint) and
    OpenAIEmbeddings or HuggingFaceEmbeddings.
    """

    def __init__(
        self,
        port: int,
        model_name: str = "",
        api_key: str = "lm-studio",
        embedding_port: int = 0,
        embedding_model_name: str = "",
        use_hf_embeddings: bool = False,
        vllm_mode: bool = False,
    ) -> None:
        """
        Args:
            port: Port for the local LLM server.
            model_name: Model name (passed to the local server).
            api_key: API key (most local servers accept any string).
            embedding_port: Port for local embedding server (0 = use HF).
            embedding_model_name: Model name for embeddings.
            use_hf_embeddings: If True, use HuggingFace SentenceTransformer
                instead of a server for embeddings.
            vllm_mode: If True, use the legacy OpenAI (not ChatOpenAI) class
                for vLLM compatibility.
        """
        if not port and not vllm_mode:
            raise ValueError("Port must be provided for local LLM server.")

        self._port = port
        self._model_name = model_name
        self._api_key = api_key
        self._embedding_port = embedding_port
        self._embedding_model_name = embedding_model_name
        self._use_hf_embeddings = use_hf_embeddings
        self._vllm_mode = vllm_mode
        self._base_url = f"http://localhost:{port}/v1" if port else ""

    def get_langchain_llm(
        self,
        streaming: bool = False,
        temperature: float = 0,
    ) -> Any:
        """Return a ChatOpenAI or OpenAI instance pointed at the local server."""
        if self._vllm_mode:
            from langchain.llms import OpenAI
            from src.utils.logger_utils import log

            if streaming:
                log(
                    "WARNING: vllm does not support streaming. "
                    "Setting stream=False for vllm model."
                )
            return OpenAI(
                openai_api_base=self._base_url,
                model_name=self._model_name,
                temperature=temperature,
                max_retries=1,
                streaming=False,
            )
        else:
            from langchain.chat_models import ChatOpenAI

            return ChatOpenAI(
                openai_api_key=self._api_key,
                openai_api_base=self._base_url,
                model_name=self._model_name,
                temperature=temperature,
                max_retries=1,
                streaming=streaming,
            )

    def get_embedding_model(self) -> Any:
        """
        Return an embedding model.

        If use_hf_embeddings is True, returns HuggingFaceEmbeddings
        (SentenceTransformer). Otherwise returns OpenAIEmbeddings
        pointed at the local embedding server.
        """
        if self._use_hf_embeddings or not self._embedding_port:
            from langchain_community.embeddings import HuggingFaceEmbeddings

            return HuggingFaceEmbeddings(
                model_name=self._embedding_model_name or "all-MiniLM-L6-v2",
                encode_kwargs={"batch_size": 128},
            )

        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            api_key=self._api_key,
            base_url=f"http://localhost:{self._embedding_port}/v1",
            model=self._embedding_model_name,
            embedding_ctx_length=8191,
            tiktoken_enabled=False,
            tiktoken_model_name=self._embedding_model_name,
        )
