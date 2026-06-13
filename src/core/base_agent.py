"""Abstract base for all agents.

A :class:`BaseAgent` carries optional custom instructions, declares its
:class:`~src.config.enums.AgentType`, and exposes an asynchronous :meth:`run`
entrypoint. This module depends only on the light-weight ``config`` package so
agents can be referenced without importing heavy runtime dependencies.
"""
from __future__ import annotations

import abc

from src.config.enums import AgentType


class BaseAgent(abc.ABC):
    """Abstract agent with a type and an async ``run`` entrypoint."""

    #: The role this agent plays; set by concrete subclasses.
    agent_type: AgentType

    def __init__(self, custom_instructions: str | None = None) -> None:
        self.custom_instructions = custom_instructions

    @classmethod
    def get_agent_type(cls) -> AgentType:
        """Return the agent's :class:`AgentType`."""
        return cls.agent_type

    @abc.abstractmethod
    async def run(self, query: str) -> str:
        """Execute the agent against ``query`` and return its result."""
        raise NotImplementedError
