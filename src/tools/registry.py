"""
Tool registry with decorator-based auto-registration.

Provides a global registry for BaseTool subclasses and utilities
for discovering, loading, and generating prompts from registered tools.
"""
from __future__ import annotations

import importlib
import os
import pkgutil
from typing import Any, Optional

from src.tools.base import BaseTool

# Global registry: tool name -> tool class
_REGISTRY: dict[str, type[BaseTool]] = {}


def register_tool(cls: type[BaseTool]) -> type[BaseTool]:
    """
    Class decorator that registers a BaseTool subclass in the global registry.

    Usage:
        @register_tool
        class MyCustomTool(BaseTool):
            \"\"\"Does something useful.\"\"\"

            async def _arun(self, query: str) -> str:
                return "result"

    Raises:
        ValueError: If a tool with the same name is already registered.
    """
    if not issubclass(cls, BaseTool):
        raise TypeError(f"{cls.__name__} must be a subclass of BaseTool")

    if cls.name in _REGISTRY:
        raise ValueError(
            f"Tool '{cls.name}' is already registered by {_REGISTRY[cls.name].__name__}. "
            f"Cannot register duplicate from {cls.__name__}."
        )

    _REGISTRY[cls.name] = cls
    return cls


def unregister_tool(name: str) -> None:
    """Remove a tool from the registry by name."""
    if name in _REGISTRY:
        del _REGISTRY[name]


def clear_registry() -> None:
    """Clear all registered tools. Useful for testing."""
    _REGISTRY.clear()


class ToolRegistry:
    """
    Manager class for discovering, instantiating, and querying registered tools.
    """

    @staticmethod
    def get_registered_classes() -> dict[str, type[BaseTool]]:
        """Return a copy of the registry mapping name -> class."""
        return dict(_REGISTRY)

    @staticmethod
    def get_all_tools(**init_kwargs: Any) -> list[BaseTool]:
        """
        Instantiate and return all registered tool classes.

        Args:
            **init_kwargs: Keyword arguments passed to each tool's __init__.

        Returns:
            List of instantiated BaseTool objects.
        """
        tools = []
        for cls in _REGISTRY.values():
            try:
                tool = cls(**init_kwargs)
                tools.append(tool)
            except TypeError:
                # If the tool requires specific init args, skip it
                # and let the caller handle instantiation
                pass
        return tools

    @staticmethod
    def get_tool_by_name(name: str, **init_kwargs: Any) -> Optional[BaseTool]:
        """
        Get an instantiated tool by its registered name.

        Args:
            name: The registered tool name.
            **init_kwargs: Keyword arguments passed to the tool's __init__.

        Returns:
            An instantiated BaseTool, or None if not found.
        """
        cls = _REGISTRY.get(name)
        if cls is None:
            return None
        return cls(**init_kwargs)

    @staticmethod
    def get_tools_prompt(**init_kwargs: Any) -> str:
        """
        Generate a formatted prompt string listing all registered tools
        with their names, parameters, and descriptions.

        This is suitable for inclusion in an LLM system prompt to inform
        the model about available tools.

        Returns:
            A multi-line string with tool descriptions.
        """
        entries = []
        for name, cls in sorted(_REGISTRY.items()):
            # Generate the parameter list
            params = []
            if cls.parameters_schema and "properties" in cls.parameters_schema:
                for param_name, param_info in cls.parameters_schema["properties"].items():
                    param_type = param_info.get("type", "string")
                    params.append(f"{param_name}: {param_type}")

            params_str = ", ".join(params)
            description = cls.description or "No description available."
            entries.append(f"{name}({params_str}) -> str\n - {description}")

        return "\n".join(entries)

    @staticmethod
    def discover_and_load(package_path: str, package_name: str = "") -> int:
        """
        Walk a package directory and import all Python modules within it.

        This triggers any @register_tool decorators in those modules,
        populating the global registry.

        Args:
            package_path: Filesystem path to the package directory.
            package_name: Dotted Python package name (e.g., 'src.tools.macos').
                If provided, uses importlib for proper package resolution.

        Returns:
            The number of modules loaded.
        """
        loaded = 0

        if package_name:
            # Use package-based import (preferred)
            package = importlib.import_module(package_name)
            if hasattr(package, "__path__"):
                for importer, modname, ispkg in pkgutil.walk_packages(
                    package.__path__, prefix=package.__name__ + "."
                ):
                    if not modname.startswith("_"):
                        importlib.import_module(modname)
                        loaded += 1
        else:
            # Filesystem-based import (fallback)
            for filename in sorted(os.listdir(package_path)):
                if (
                    filename.endswith(".py")
                    and not filename.startswith("_")
                ):
                    module_name = filename[:-3]
                    spec = importlib.util.spec_from_file_location(
                        module_name,
                        os.path.join(package_path, filename),
                    )
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        loaded += 1

        return loaded

    @staticmethod
    def get_langchain_tools(
        filter_names: Optional[set[str]] = None,
        **init_kwargs: Any,
    ) -> list[Any]:
        """
        Get LangChain-compatible Tool objects for registered tools.

        Args:
            filter_names: If provided, only return tools whose names are in this set.
            **init_kwargs: Passed to each tool's __init__.

        Returns:
            List of LangChain Tool objects ready for use with LLMCompiler.
        """
        tools = []
        for name, cls in _REGISTRY.items():
            if filter_names is not None and name not in filter_names:
                continue
            try:
                instance = cls(**init_kwargs)
                tools.append(instance.to_langchain_tool())
            except TypeError:
                pass
        return tools
