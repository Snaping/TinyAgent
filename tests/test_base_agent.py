"""Tests for BaseAgent abstract class."""
import pytest
import asyncio

from src.core.base_agent import BaseAgent


class TestBaseAgent:
    """Test the BaseAgent abstract base class."""

    def test_cannot_instantiate_directly(self):
        """BaseAgent cannot be instantiated without implementing abstract methods."""
        with pytest.raises(TypeError):
            BaseAgent()

    @pytest.mark.asyncio
    async def test_subclass_run(self):
        """Test that a properly implemented subclass can run."""

        class TestAgent(BaseAgent):
            async def run(self, query: str) -> str:
                return f"Handled: {query}"

            def get_agent_type(self) -> str:
                return "test"

        agent = TestAgent()
        result = await agent.run("hello")
        assert result == "Handled: hello"

    def test_get_agent_type(self):
        """Test the get_agent_type method."""

        class TypedAgent(BaseAgent):
            async def run(self, query: str) -> str:
                return "ok"

            def get_agent_type(self) -> str:
                return "custom_type"

        agent = TypedAgent()
        assert agent.get_agent_type() == "custom_type"

    def test_custom_instructions(self):
        """Test custom instructions storage."""

        class InstrAgent(BaseAgent):
            async def run(self, query: str) -> str:
                return "ok"

            def get_agent_type(self) -> str:
                return "instr"

        agent = InstrAgent(custom_instructions="Be helpful")
        assert agent.get_custom_instructions() == "Be helpful"

        agent_no_instr = InstrAgent()
        assert agent_no_instr.get_custom_instructions() is None

    def test_subagent_inherits_base_agent(self):
        """Test that SubAgent inherits from BaseAgent."""
        pytest.importorskip("langchain")
        from src.tiny_agent.sub_agents.sub_agent import SubAgent
        assert issubclass(SubAgent, BaseAgent)
