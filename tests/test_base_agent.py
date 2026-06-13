"""Tests for :class:`src.core.base_agent.BaseAgent`.

Verifies the abstract contract, custom-instruction storage, the ``agent_type``
accessor, the async ``run`` entrypoint, and that the legacy ``SubAgent`` was
re-parented onto ``BaseAgent``.
"""
from __future__ import annotations

import pytest

from src.config.enums import AgentType
from src.core.base_agent import BaseAgent


class _ConcreteAgent(BaseAgent):
    agent_type = AgentType.MAIN

    async def run(self, query: str) -> str:
        return f"ran: {query}"


class TestBaseAgent:
    def test_cannot_instantiate_directly(self):
        with pytest.raises(TypeError):
            BaseAgent()  # type: ignore[abstract]

    def test_custom_instructions(self):
        agent = _ConcreteAgent(custom_instructions="be terse")
        assert agent.custom_instructions == "be terse"

    def test_get_agent_type(self):
        assert _ConcreteAgent.get_agent_type() == AgentType.MAIN

    async def test_subclass_run(self):
        agent = _ConcreteAgent()
        assert await agent.run("hello") == "ran: hello"

    def test_subagent_inherits_base_agent(self):
        from src.tiny_agent.sub_agents.sub_agent import SubAgent

        assert issubclass(SubAgent, BaseAgent)
