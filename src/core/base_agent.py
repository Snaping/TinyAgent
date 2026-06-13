"""Abstract base class for all agents in the TinyAgent framework."""
from __future__ import annotations

import abc
from typing import Any, Optional


class BaseAgent(abc.ABC):
    """
    Abstract base class that defines the standard interface for all agents.

    Both MainAgent (the top-level orchestrator) and SubAgents (specialized
    sub-agents like ComposeEmailAgent, NotesAgent, etc.) must inherit from
    this class and implement the required methods.
    """

    _CONTEXT_LENGTH_TRUST = 500

    def __init__(
        self,
        custom_instructions: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        self._custom_instructions = custom_instructions

    @abc.abstractmethod
    async def run(self, query: str) -> str:
        """
        Execute the agent with the given query and return the result.

        Args:
            query: The user's input query or instruction.

        Returns:
            The agent's response as a string.
        """
        ...

    @abc.abstractmethod
    def get_agent_type(self) -> str:
        """
        Return a string identifier for the agent type.

        Returns:
            A string like 'main', 'sub_agent', 'compose_email', etc.
        """
        ...

    def get_custom_instructions(self) -> Optional[str]:
        """Return the custom instructions for this agent, if any."""
        return self._custom_instructions
