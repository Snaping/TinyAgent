"""Bridge between the framework's :class:`BaseTool` and the legacy LangChain tool.

This module imports LangChain (via the vendored tool) lazily and only when a
caller explicitly asks to convert a tool. Keeping the import here means the core
``src.tools`` package can be used without LangChain installed.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from src.tools.base import BaseTool


def to_langchain_tool(tool: "BaseTool") -> Any:
    """Wrap a :class:`BaseTool` instance as a vendored LangChain ``Tool``.

    The resulting tool exposes the framework tool's name, prompt description,
    argument schema, and async ``arun`` coroutine.
    """
    # Imports LangChain transitively; raises ImportError if it is unavailable.
    from src.tools._vendored_tool import Tool

    return Tool(
        name=tool.name,
        func=None,
        description=tool.get_tool_prompt_entry(),
        coroutine=tool.arun,
        args_schema=tool.get_args_schema(),
    )
