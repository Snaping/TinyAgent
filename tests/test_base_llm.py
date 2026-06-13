"""Tests for :mod:`src.llm` (base factory + OpenAI/Azure/Local clients).

LangChain is not installed in this environment, and the clients import it lazily
inside ``get_langchain_llm`` / ``get_embedding_model``. Each test injects a fake
module into ``sys.modules`` so the lazy ``from langchain_* import ...`` resolves
to a stub that simply records the kwargs it was constructed with. No network and
no real LangChain are required.
"""
from __future__ import annotations

import sys
import types

import pytest

from src.config.enums import ModelType
from src.llm.azure_client import AzureClient
from src.llm.base import BaseLLMClient
from src.llm.local_client import LocalClient
from src.llm.openai_client import OpenAIClient


def _fake_submodule(monkeypatch, dotted: str, **attrs):
    """Install a fake module (and any parent packages) into ``sys.modules``."""
    parts = dotted.split(".")
    for i in range(1, len(parts)):
        parent_name = ".".join(parts[:i])
        if parent_name not in sys.modules:
            parent = types.ModuleType(parent_name)
            parent.__path__ = []  # type: ignore[attr-defined]  # mark as package
            monkeypatch.setitem(sys.modules, parent_name, parent)
    module = types.ModuleType(dotted)
    for key, value in attrs.items():
        setattr(module, key, value)
    monkeypatch.setitem(sys.modules, dotted, module)
    if len(parts) > 1:
        setattr(sys.modules[".".join(parts[:-1])], parts[-1], module)
    return module


def _recorder():
    """Return ``(captured_dict, FakeClass)`` where FakeClass stores its kwargs."""
    captured: dict = {}

    class _Fake:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    return captured, _Fake


class TestOpenAIClient:
    def test_init_requires_api_key(self):
        with pytest.raises(ValueError):
            OpenAIClient(api_key=None)

    def test_init_stores_params(self):
        client = OpenAIClient(api_key="sk-test", model_name="gpt-4o")
        assert client.api_key == "sk-test"
        assert client.model_name == "gpt-4o"

    def test_get_langchain_llm(self, monkeypatch):
        captured, FakeChatOpenAI = _recorder()
        _fake_submodule(monkeypatch, "langchain_openai", ChatOpenAI=FakeChatOpenAI)

        client = OpenAIClient(api_key="sk-test", model_name="gpt-4")
        llm = client.get_langchain_llm(stream=True, temperature=0.5)

        assert isinstance(llm, FakeChatOpenAI)
        assert captured["model"] == "gpt-4"
        assert captured["api_key"] == "sk-test"
        assert captured["streaming"] is True
        assert captured["temperature"] == 0.5

    def test_get_embedding_model(self, monkeypatch):
        captured, FakeEmbeddings = _recorder()
        _fake_submodule(
            monkeypatch, "langchain_openai", OpenAIEmbeddings=FakeEmbeddings
        )

        client = OpenAIClient(api_key="sk-test", model_name="gpt-4")
        emb = client.get_embedding_model("text-embedding-3-small")

        assert isinstance(emb, FakeEmbeddings)
        assert captured["model"] == "text-embedding-3-small"
        assert captured["api_key"] == "sk-test"


class TestAzureClient:
    def test_init_requires_all_params(self):
        # Missing endpoint / api_version / deployment must raise.
        with pytest.raises(ValueError):
            AzureClient(api_key="k")

    def test_get_langchain_llm(self, monkeypatch):
        captured, FakeAzureChat = _recorder()
        _fake_submodule(
            monkeypatch, "langchain_openai", AzureChatOpenAI=FakeAzureChat
        )

        client = AzureClient(
            api_key="k",
            endpoint="https://example.openai.azure.com",
            api_version="2024-02-01",
            deployment="my-deployment",
        )
        llm = client.get_langchain_llm()

        assert isinstance(llm, FakeAzureChat)
        assert captured["azure_endpoint"] == "https://example.openai.azure.com"
        assert captured["azure_deployment"] == "my-deployment"
        assert captured["api_version"] == "2024-02-01"

    def test_get_embedding_model(self, monkeypatch):
        captured, FakeAzureEmb = _recorder()
        _fake_submodule(
            monkeypatch, "langchain_openai", AzureOpenAIEmbeddings=FakeAzureEmb
        )

        client = AzureClient(
            api_key="k",
            endpoint="https://example.openai.azure.com",
            api_version="2024-02-01",
            deployment="my-deployment",
            embedding_deployment="emb-deployment",
        )
        emb = client.get_embedding_model()

        assert isinstance(emb, FakeAzureEmb)
        assert captured["azure_deployment"] == "emb-deployment"


class TestLocalClient:
    def test_init_requires_port(self):
        # A port is required to serve a local LLM; without one, requesting the
        # LangChain LLM raises.
        client = LocalClient(model_name="local-model", port=None)
        with pytest.raises(ValueError):
            client.get_langchain_llm()

    def test_get_langchain_llm(self, monkeypatch):
        captured, FakeChatOpenAI = _recorder()
        _fake_submodule(monkeypatch, "langchain_openai", ChatOpenAI=FakeChatOpenAI)

        client = LocalClient(model_name="local-model", port=1234)
        llm = client.get_langchain_llm()

        assert isinstance(llm, FakeChatOpenAI)
        assert captured["base_url"] == "http://localhost:1234/v1"
        assert captured["model"] == "local-model"

    def test_get_langchain_llm_vllm_mode(self, monkeypatch):
        captured, FakeOpenAI = _recorder()
        _fake_submodule(monkeypatch, "langchain_openai", OpenAI=FakeOpenAI)

        client = LocalClient(model_name="local-model", port=1234, is_vllm=True)
        llm = client.get_langchain_llm()

        assert isinstance(llm, FakeOpenAI)
        assert captured["openai_api_base"] == "http://localhost:1234/v1"
        assert captured["model_name"] == "local-model"

    def test_get_embedding_model_hf(self, monkeypatch):
        captured, FakeHFEmb = _recorder()
        _fake_submodule(
            monkeypatch,
            "langchain_community.embeddings",
            HuggingFaceEmbeddings=FakeHFEmb,
        )

        client = LocalClient(model_name="local-model", port=None)
        emb = client.get_embedding_model()

        assert isinstance(emb, FakeHFEmb)
        assert captured["model_name"] == "local-model"

    def test_get_embedding_model_server(self, monkeypatch):
        captured, FakeEmbeddings = _recorder()
        _fake_submodule(
            monkeypatch, "langchain_openai", OpenAIEmbeddings=FakeEmbeddings
        )

        client = LocalClient(model_name="local-model", port=4321, context_length=256)
        emb = client.get_embedding_model()

        assert isinstance(emb, FakeEmbeddings)
        assert captured["base_url"] == "http://localhost:4321/v1"
        assert captured["embedding_ctx_length"] == 255


class TestBaseLLMClientFactory:
    def test_factory_openai(self):
        client = BaseLLMClient.create(ModelType.OPENAI, api_key="sk-test")
        assert isinstance(client, OpenAIClient)

    def test_factory_azure(self):
        client = BaseLLMClient.create(
            "azure",
            api_key="k",
            endpoint="https://example.openai.azure.com",
            api_version="2024-02-01",
            deployment="my-deployment",
        )
        assert isinstance(client, AzureClient)

    def test_factory_local(self):
        client = BaseLLMClient.create(ModelType.LOCAL, model_name="local-model")
        assert isinstance(client, LocalClient)

    def test_factory_unknown_raises(self):
        with pytest.raises(ValueError):
            BaseLLMClient.create("not-a-real-provider")
