"""
SubAgent abstract base class.

Inherits from BaseAgent and provides additional utilities for context
length management and tokenization.
"""
import abc
from typing import Optional

from langchain.llms.base import BaseLLM
from langchain_core.messages import BaseMessage, get_buffer_string

from src.core.base_agent import BaseAgent
from src.tiny_agent.config import ModelConfig
from src.tiny_agent.models import Tokenizer


class SubAgent(BaseAgent):
    """
    Abstract base class for specialized sub-agents.

    Sub-agents are smaller, focused agents that handle specific tasks
    like composing emails, generating notes, or summarizing PDFs.

    Inherits from BaseAgent and adds context length management.
    """

    _llm: BaseLLM
    _tokenizer: Tokenizer
    _context_length: int

    def __init__(
        self,
        llm: BaseLLM,
        config: ModelConfig,
        custom_instructions: Optional[str] = None,
    ) -> None:
        super().__init__(custom_instructions=custom_instructions)
        assert (
            config.tokenizer is not None
        ), "Tokenizer must be provided for sub-agents."
        self._llm = llm
        self._tokenizer = config.tokenizer
        self._context_length = config.context_length

    @abc.abstractmethod
    async def __call__(self, *args, **kwargs) -> str:
        """Execute the sub-agent's specific task."""
        pass

    async def run(self, query: str) -> str:
        """
        BaseAgent interface: delegates to __call__ with the query.

        Sub-classes may override this if they need different behavior.
        """
        return await self.__call__(query)

    def get_agent_type(self) -> str:
        return "sub_agent"

    def check_context_length(
        self, messages: list[BaseMessage], context: str
    ) -> str | None:
        """
        Checks if the final length of the messages exceeds the context length,
        and if so, removes the excess tokens from the context.
        Returns None if context fits.
        """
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
