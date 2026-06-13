"""A registry for :class:`~src.tools.base.BaseTool` subclasses.

Tools register themselves with the module-level :data:`registry` singleton via
the :func:`register_tool` decorator. The registry can then enumerate tools,
render their combined prompt block, hand back LangChain-compatible wrappers, and
auto-discover tool modules inside a package.

This module is intentionally LangChain-free: the only LangChain-touching path
(:meth:`ToolRegistry.get_langchain_tools`) defers to each tool's lazy
``to_langchain_tool`` and therefore only imports LangChain when actually called.
"""
from __future__ import annotations

import importlib
import pkgutil
from typing import Any, Callable, Iterable

from src.tools.base import BaseTool


class ToolRegistry:
    """An in-memory registry mapping tool *names* to ``BaseTool`` subclasses."""

    def __init__(self) -> None:
        self._tools: dict[str, type[BaseTool]] = {}

    # --- Registration ---

    def register(
        self, tool_cls: type[BaseTool], name: str | None = None
    ) -> type[BaseTool]:
        """Register ``tool_cls`` under ``name`` (defaults to the tool's name).

        Raises:
            TypeError: if ``tool_cls`` is not a ``BaseTool`` subclass.
            ValueError: if the resolved name is already registered.
        """
        if not (isinstance(tool_cls, type) and issubclass(tool_cls, BaseTool)):
            raise TypeError(
                f"Can only register BaseTool subclasses, got {tool_cls!r}"
            )
        key = name or tool_cls.name
        if not key:
            raise ValueError(f"Tool {tool_cls!r} has no name to register under")
        if key in self._tools:
            raise ValueError(f"A tool named {key!r} is already registered")
        self._tools[key] = tool_cls
        return tool_cls

    def unregister(self, name: str) -> None:
        """Remove the tool registered under ``name`` (raises ``KeyError`` if absent)."""
        del self._tools[name]

    def clear(self) -> None:
        """Remove every registered tool."""
        self._tools.clear()

    # --- Introspection ---

    def _instantiate(self, key: str, tool_cls: type[BaseTool]) -> BaseTool:
        instance = tool_cls()
        # Ensure the instance reports the name it is registered under, even when
        # registered under an explicit override that differs from the class name.
        instance.name = key
        return instance

    def get_registered_classes(self) -> list[type[BaseTool]]:
        """Return the registered tool *classes*."""
        return list(self._tools.values())

    def get_all_tools(self) -> list[BaseTool]:
        """Return a freshly instantiated tool for every registered class."""
        return [self._instantiate(key, cls) for key, cls in self._tools.items()]

    def get_tool_by_name(self, name: str) -> BaseTool:
        """Return an instance of the tool registered under ``name``.

        Raises:
            KeyError: if no tool is registered under ``name``.
        """
        tool_cls = self._tools[name]
        return self._instantiate(name, tool_cls)

    def get_tools_prompt(self) -> str:
        """Return the concatenated prompt entries for all registered tools."""
        return "\n\n".join(
            tool.get_tool_prompt_entry() for tool in self.get_all_tools()
        )

    def get_langchain_tools(self, names: Iterable[str] | None = None) -> list[Any]:
        """Return LangChain-wrapped tools, optionally filtered by ``names``.

        Imports LangChain lazily (via each tool's ``to_langchain_tool``); raises
        :class:`ImportError` if LangChain is not installed.
        """
        if names is None:
            tools = self.get_all_tools()
        else:
            wanted = list(names)
            tools = [self.get_tool_by_name(name) for name in wanted]
        return [tool.to_langchain_tool() for tool in tools]

    # --- Discovery ---

    def discover_and_load(self, package: str) -> None:
        """Import every submodule of ``package`` so decorators register tools.

        ``package`` is a dotted module path (e.g. ``"src.tools.macos"``). The
        package itself is imported first, then each of its submodules, which
        triggers any ``@register_tool`` decorators defined within them.
        """
        pkg = importlib.import_module(package)
        pkg_path = getattr(pkg, "__path__", None)
        if pkg_path is None:
            return  # Not a package; importing the module already ran its body.
        for module_info in pkgutil.iter_modules(pkg_path):
            if module_info.name.startswith("_"):
                continue
            importlib.import_module(f"{package}.{module_info.name}")


#: Process-wide registry singleton used by :func:`register_tool`.
registry = ToolRegistry()


def register_tool(
    name_or_cls: type[BaseTool] | str | None = None,
    *,
    name: str | None = None,
) -> Any:
    """Decorator registering a ``BaseTool`` subclass with the global registry.

    Supports both bare and parameterised forms::

        @register_tool
        class FooTool(BaseTool): ...

        @register_tool(name="custom_name")
        class BarTool(BaseTool): ...
    """
    # Bare form: @register_tool
    if isinstance(name_or_cls, type):
        registry.register(name_or_cls)
        return name_or_cls

    # Parameterised form: @register_tool(name=...) or @register_tool("name")
    explicit_name = name if name is not None else name_or_cls

    def decorator(tool_cls: type[BaseTool]) -> type[BaseTool]:
        registry.register(tool_cls, name=explicit_name)
        return tool_cls

    return decorator
