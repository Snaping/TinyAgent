"""Abstract base for LLM-backed sub-agents.

``SubAgent`` is a :class:`~src.core.base_agent.BaseAgent` whose work is performed
through an abstract ``__call__``. The LangChain / tokenizer / legacy-config
dependencies are referenced only as type annotations (guarded by
``TYPE_CHECKING``) or imported lazily at call time, so importing this module does
not pull in LangChain or torch.
"""
from __future__ import annotations

import abc
from typing import TYPE_CHECKING

from src.config.enums import AgentType
from src.core.base_agent import BaseAgent

if TYPE_CHECKING:
    from langchain.llms.base import BaseLLM
    from langchain_core.messages import BaseMessage

    from src.tiny_agent.config import ModelConfig
    from src.tiny_agent.models import Tokenizer


class SubAgent(BaseAgent, abc.ABC):
    # A constant to make the context length check more conservative
    # And to allow for more output tokens to be generated
    _CONTEXT_LENGTH_TRUST = 500

    agent_type = AgentType.SUB_AGENT

    _llm: "BaseLLM"
    _tokenizer: "Tokenizer"
    _context_length: int
    _custom_instructions: str | None

    def __init__(
        self,
        llm: "BaseLLM",
        config: "ModelConfig",
        custom_instructions: str | None,
    ) -> None:
        assert (
            config.tokenizer is not None
        ), "Tokenizer must be provided for sub-agents."
        super().__init__(custom_instructions=custom_instructions)
        self._llm = llm
        self._tokenizer = config.tokenizer
        self._context_length = config.context_length
        self._custom_instructions = custom_instructions

    @abc.abstractmethod
    async def __call__(self, *args, **kwargs) -> str:
        pass

    async def run(self, *args, **kwargs) -> str:
        """Default :class:`BaseAgent` entrypoint delegating to ``__call__``."""
        return await self(*args, **kwargs)

    def check_context_length(
        self, messages: list["BaseMessage"], context: str
    ) -> str | None:
        """
        Checks if the final length of the messages is greater than the context length,
        and if so, removes the excess tokens from the context. If no, return None.
        """
        from langchain_core.messages import get_buffer_string

        text = get_buffer_string(messages)
        total_length = len(self._tokenizer.encode(text))
        length_to_remove = total_length - self._context_length

        if length_to_remove <= 0:
            return None

        context = self._tokenizer.decode(
            self._tokenizer.encode(context)[
                : -length_to_remove - self._CONTEXT_LENGTH_TRUST
            ]
        )

        return context
