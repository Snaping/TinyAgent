"""Tests for BaseLLMClient implementations."""
import pytest
from unittest.mock import patch, MagicMock


class TestOpenAIClient:
    """Test the OpenAI LLM client."""

    def test_init_requires_api_key(self):
        from src.llm.openai_client import OpenAIClient

        with pytest.raises(ValueError, match="API key must be provided"):
            OpenAIClient(api_key="")

    def test_init_stores_params(self):
        from src.llm.openai_client import OpenAIClient

        client = OpenAIClient(
            api_key="sk-test-key",
            model_name="gpt-4",
            embedding_model_name="text-embedding-3-small",
        )
        assert client._api_key == "sk-test-key"
        assert client._model_name == "gpt-4"
        assert client._embedding_model_name == "text-embedding-3-small"

    def test_get_langchain_llm(self):
        from src.llm.openai_client import OpenAIClient

        mock_chat = MagicMock()
        with patch.dict("sys.modules", {"langchain": MagicMock(), "langchain.chat_models": MagicMock(ChatOpenAI=mock_chat)}):
            client = OpenAIClient(api_key="sk-test", model_name="gpt-4")
            llm = client.get_langchain_llm(streaming=True, temperature=0.5)
            mock_chat.assert_called_once_with(
                model_name="gpt-4",
                openai_api_key="sk-test",
                streaming=True,
                temperature=0.5,
            )

    def test_get_embedding_model(self):
        from src.llm.openai_client import OpenAIClient

        mock_emb = MagicMock()
        with patch.dict("sys.modules", {"langchain_openai": MagicMock(OpenAIEmbeddings=mock_emb)}):
            client = OpenAIClient(api_key="sk-test", embedding_model_name="text-embedding-3-small")
            emb = client.get_embedding_model()
            mock_emb.assert_called_once_with(
                api_key="sk-test",
                model="text-embedding-3-small",
            )


class TestAzureClient:
    """Test the Azure LLM client."""

    def test_init_requires_all_params(self):
        from src.llm.azure_client import AzureClient

        with pytest.raises(ValueError, match="API key"):
            AzureClient(
                api_key="", endpoint="https://test.openai.azure.com",
                api_version="2023-12-01-preview", deployment_name="gpt-4",
            )

        with pytest.raises(ValueError, match="endpoint"):
            AzureClient(
                api_key="key", endpoint="",
                api_version="2023-12-01-preview", deployment_name="gpt-4",
            )

        with pytest.raises(ValueError, match="API version"):
            AzureClient(
                api_key="key", endpoint="https://test.openai.azure.com",
                api_version="", deployment_name="gpt-4",
            )

        with pytest.raises(ValueError, match="deployment"):
            AzureClient(
                api_key="key", endpoint="https://test.openai.azure.com",
                api_version="2023-12-01-preview", deployment_name="",
            )

    def test_get_langchain_llm(self):
        from src.llm.azure_client import AzureClient

        mock_azure = MagicMock()
        with patch.dict("sys.modules", {"langchain": MagicMock(), "langchain.chat_models": MagicMock(AzureChatOpenAI=mock_azure)}):
            client = AzureClient(
                api_key="az-key",
                endpoint="https://test.openai.azure.com",
                api_version="2023-12-01-preview",
                deployment_name="my-gpt4",
            )
            llm = client.get_langchain_llm(streaming=False)
            mock_azure.assert_called_once_with(
                api_key="az-key",
                api_version="2023-12-01-preview",
                azure_endpoint="https://test.openai.azure.com",
                azure_deployment="my-gpt4",
                streaming=False,
            )

    def test_get_embedding_model(self):
        from src.llm.azure_client import AzureClient

        mock_emb = MagicMock()
        with patch.dict("sys.modules", {"langchain_openai": MagicMock(AzureOpenAIEmbeddings=mock_emb)}):
            client = AzureClient(
                api_key="az-key",
                endpoint="https://test.openai.azure.com",
                api_version="2023-12-01-preview",
                deployment_name="my-gpt4",
                embedding_deployment_name="my-embed",
                embedding_model_name="text-embedding-ada-002",
            )
            emb = client.get_embedding_model()
            mock_emb.assert_called_once_with(
                api_key="az-key",
                api_version="2023-12-01-preview",
                azure_endpoint="https://test.openai.azure.com",
                azure_deployment="my-embed",
                model="text-embedding-ada-002",
            )


class TestLocalClient:
    """Test the Local LLM client."""

    def test_init_requires_port(self):
        from src.llm.local_client import LocalClient

        with pytest.raises(ValueError, match="Port must be provided"):
            LocalClient(port=0)

    def test_get_langchain_llm(self):
        from src.llm.local_client import LocalClient

        mock_chat = MagicMock()
        with patch.dict("sys.modules", {"langchain": MagicMock(), "langchain.chat_models": MagicMock(ChatOpenAI=mock_chat)}):
            client = LocalClient(port=8080, model_name="my-model", api_key="lm-studio")
            llm = client.get_langchain_llm(streaming=True, temperature=0.7)
            mock_chat.assert_called_once_with(
                openai_api_key="lm-studio",
                openai_api_base="http://localhost:8080/v1",
                model_name="my-model",
                temperature=0.7,
                max_retries=1,
                streaming=True,
            )

    def test_get_langchain_llm_vllm_mode(self):
        from src.llm.local_client import LocalClient

        mock_openai = MagicMock()
        mock_log = MagicMock()
        with patch.dict("sys.modules", {
            "langchain": MagicMock(),
            "langchain.llms": MagicMock(OpenAI=mock_openai),
            "src.utils.logger_utils": MagicMock(log=mock_log),
        }):
            client = LocalClient(port=8000, model_name="vllm-model", vllm_mode=True)
            llm = client.get_langchain_llm(streaming=True)
            mock_openai.assert_called_once()
            call_kwargs = mock_openai.call_args
            assert call_kwargs[1]["streaming"] is False

    def test_get_embedding_model_hf(self):
        from src.llm.local_client import LocalClient

        mock_hf = MagicMock()
        with patch.dict("sys.modules", {"langchain_community": MagicMock(), "langchain_community.embeddings": MagicMock(HuggingFaceEmbeddings=mock_hf)}):
            client = LocalClient(
                port=8080, use_hf_embeddings=True, embedding_model_name="all-MiniLM-L6-v2"
            )
            emb = client.get_embedding_model()
            mock_hf.assert_called_once()

    def test_get_embedding_model_server(self):
        from src.llm.local_client import LocalClient

        mock_emb = MagicMock()
        with patch.dict("sys.modules", {"langchain_openai": MagicMock(OpenAIEmbeddings=mock_emb)}):
            client = LocalClient(
                port=8080,
                embedding_port=8081,
                embedding_model_name="local-embed",
            )
            emb = client.get_embedding_model()
            mock_emb.assert_called_once()


class TestBaseLLMClientFactory:
    """Test the BaseLLMClient.from_settings factory."""

    def test_factory_openai(self):
        from src.llm.base import BaseLLMClient

        client = BaseLLMClient.from_settings(
            "openai", api_key="sk-test", model_name="gpt-4"
        )
        from src.llm.openai_client import OpenAIClient
        assert isinstance(client, OpenAIClient)

    def test_factory_azure(self):
        from src.llm.base import BaseLLMClient

        client = BaseLLMClient.from_settings(
            "azure",
            api_key="az-key",
            endpoint="https://test.azure.com",
            api_version="2023-12-01-preview",
            deployment_name="gpt-4",
        )
        from src.llm.azure_client import AzureClient
        assert isinstance(client, AzureClient)

    def test_factory_local(self):
        from src.llm.base import BaseLLMClient

        client = BaseLLMClient.from_settings(
            "local", port=8080, model_name="test-model"
        )
        from src.llm.local_client import LocalClient
        assert isinstance(client, LocalClient)

    def test_factory_unknown_raises(self):
        from src.llm.base import BaseLLMClient

        with pytest.raises(ValueError, match="Unknown provider"):
            BaseLLMClient.from_settings("unknown")
