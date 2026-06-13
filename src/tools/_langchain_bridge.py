"""Bridge module for converting BaseTool to LangChain Tool objects."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable, Optional

if TYPE_CHECKING:
    from src.tools.base import BaseTool


def create_langchain_tool(tool_instance: "BaseTool") -> Any:
    """
    Wrap a BaseTool instance into a LangChain Tool object that the
    existing LLMCompiler engine can use.

    This imports from the vendored src.tools.base (LangChain Tool)
    to maintain full compatibility with the existing pipeline.
    """
    from src.tools._vendored_tool import Tool

    async def _coroutine(*args: Any, **kwargs: Any) -> str:
        """Wrapper that calls the BaseTool's _arun method."""
        if args and not kwargs:
            # LangChain sometimes passes positional args.
            # Map them to keyword args using the schema's property order.
            if tool_instance.parameters_schema and "properties" in tool_instance.parameters_schema:
                param_names = list(tool_instance.parameters_schema["properties"].keys())
                kwargs = dict(zip(param_names, args))
                args = ()
        return await tool_instance._arun(**kwargs)

    # Build the description in the format expected by LLMCompiler
    description = tool_instance.description or ""
    if tool_instance.parameters_schema and "properties" in tool_instance.parameters_schema:
        param_parts = []
        for pname, pinfo in tool_instance.parameters_schema["properties"].items():
            ptype = pinfo.get("type", "string")
            param_parts.append(f"{pname}: {ptype}")
        params_str = ", ".join(param_parts)
        description = f"{tool_instance.name}({params_str}) -> str\n - {description}"

    return Tool(
        name=tool_instance.name,
        func=None,
        coroutine=_coroutine,
        description=description,
    )
