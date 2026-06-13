"""
Shim layer: bridge between the old model_utils API and the new BaseLLMClient system.

The original get_model() and get_embedding_model() functions are preserved
for backward compatibility, but internally use the new LLM client classes.
"""
from __future__ import annotations

from typing import Any, Optional


def get_model(
    model_type: str,
    model_name: str,
    api_key: str,
    vllm_port: Optional[int],
    stream: bool,
    temperature: float = 0,
    azure_endpoint: Optional[str] = None,
    azure_deployment: Optional[str] = None,
    azure_api_version: Optional[str] = None,
) -> Any:
    """
    Create a LangChain LLM model instance.

    This is a backward-compatible shim that internally uses the new
    BaseLLMClient system.
    """
    from src.llm import OpenAIClient, AzureClient, LocalClient

    if model_type == "openai":
        client = OpenAIClient(api_key=api_key, model_name=model_name)
        return client.get_langchain_llm(streaming=stream, temperature=temperature)

    elif model_type == "vllm":
        if vllm_port is None:
            raise ValueError("vllm_port must be provided for vllm model")
        client = LocalClient(
            port=vllm_port,
            model_name=model_name,
            vllm_mode=True,
        )
        return client.get_langchain_llm(streaming=stream, temperature=temperature)

    elif model_type == "local":
        if vllm_port is None:
            raise ValueError("vllm_port must be provided for local model")
        client = LocalClient(
            port=vllm_port,
            model_name=model_name,
            api_key=api_key,
        )
        return client.get_langchain_llm(streaming=stream, temperature=temperature)

    elif model_type == "azure":
        if api_key is None:
            raise ValueError("api_key must be provided for azure model")
        if azure_api_version is None:
            raise ValueError("azure_api_version must be provided for azure model")
        if azure_endpoint is None:
            raise ValueError("azure_endpoint must be provided for azure model")
        if azure_deployment is None:
            raise ValueError("azure_deployment must be provided for azure model")

        client = AzureClient(
            api_key=api_key,
            endpoint=azure_endpoint,
            api_version=azure_api_version,
            deployment_name=azure_deployment,
        )
        return client.get_langchain_llm(streaming=stream, temperature=temperature)

    else:
        raise NotImplementedError(f"Unknown model type: {model_type}")


def get_embedding_model(
    model_type: str,
    model_name: str,
    api_key: str,
    azure_embedding_deployment: str,
    azure_endpoint: Optional[str],
    azure_api_version: Optional[str],
    local_port: Optional[int],
    context_length: Optional[int],
) -> Any:
    """
    Create a LangChain embedding model instance.

    This is a backward-compatible shim that internally uses the new
    BaseLLMClient system.
    """
    from src.llm import OpenAIClient, AzureClient, LocalClient

    if model_name is None:
        raise ValueError("Embedding model's model_name must be provided")

    if model_type == "openai":
        client = OpenAIClient(
            api_key=api_key,
            embedding_model_name=model_name,
        )
        return client.get_embedding_model()

    elif model_type == "azure":
        client = AzureClient(
            api_key=api_key,
            endpoint=azure_endpoint or "",
            api_version=azure_api_version or "",
            deployment_name="",
            embedding_deployment_name=azure_embedding_deployment,
            embedding_model_name=model_name,
        )
        return client.get_embedding_model()

    elif model_type == "local":
        use_hf = local_port is None
        client = LocalClient(
            port=local_port or 0,
            embedding_port=local_port or 0,
            embedding_model_name=model_name,
            use_hf_embeddings=use_hf,
        )
        return client.get_embedding_model()

    else:
        raise NotImplementedError(f"Unknown model type: {model_type}")
