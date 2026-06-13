"""Base abstract class for all tools in the TinyAgent framework."""
from __future__ import annotations

import abc
import inspect
import re
import textwrap
from typing import Any, Callable, ClassVar, Optional

from src.tools._langchain_bridge import create_langchain_tool


def _python_type_to_json_schema(annotation: Any) -> dict[str, Any]:
    """Convert a Python type annotation to a JSON Schema type object."""
    if annotation is inspect.Parameter.empty or annotation is Any:
        return {"type": "string"}

    origin = getattr(annotation, "__origin__", None)

    if origin is list or origin is List:
        inner = annotation.__args__[0] if hasattr(annotation, "__args__") else Any
        return {"type": "array", "items": _python_type_to_json_schema(inner)}

    type_map = {
        str: "string",
        int: "integer",
        float: "number",
        bool: "boolean",
    }

    json_type = type_map.get(annotation, "string")
    return {"type": json_type}


try:
    from typing import List
except ImportError:
    List = list


def _generate_schema_from_method(method: Callable) -> dict[str, Any]:
    """
    Generate a JSON Schema from a method's signature.

    Inspects the method's parameters (excluding 'self') and their type
    annotations to produce a valid JSON Schema object.
    """
    sig = inspect.signature(method)
    properties: dict[str, Any] = {}
    required: list[str] = []

    for param_name, param in sig.parameters.items():
        if param_name == "self":
            continue

        prop_schema = _python_type_to_json_schema(param.annotation)
        properties[param_name] = prop_schema

        if param.default is inspect.Parameter.empty:
            required.append(param_name)

    schema: dict[str, Any] = {
        "type": "object",
        "properties": properties,
    }
    if required:
        schema["required"] = required

    return schema


def _snake_to_title(name: str) -> str:
    """Convert snake_case to TitleCase."""
    return "".join(word.capitalize() for word in name.split("_"))


class BaseTool(abc.ABC):
    """
    Abstract base class for all tools.

    Subclasses should define:
        - name (ClassVar[str]): Tool name. Auto-generated from class name if not set.
        - description (ClassVar[str]): Tool description. Auto-generated from docstring if not set.
        - parameters_schema (ClassVar[dict]): JSON Schema for input parameters.
          Auto-generated from _arun() signature if not set.

    And must implement:
        - _arun(**kwargs) -> str: The async execution method.

    Example:
        @register_tool
        class MyTool(BaseTool):
            \"\"\"A tool that does something useful.\"\"\"

            async def _arun(self, query: str) -> str:
                return f"Result for: {query}"
    """

    name: ClassVar[str] = ""
    description: ClassVar[str] = ""
    parameters_schema: ClassVar[Optional[dict]] = None

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """
        Automatically populate name, description, and parameters_schema
        from the subclass's metadata if not explicitly set.
        """
        super().__init_subclass__(**kwargs)

        # Auto-generate name from class name: "MyTool" -> "my_tool"
        if not cls.name:
            # Convert CamelCase to snake_case
            cls.name = re.sub(
                r"(?<=[a-z0-9])([A-Z])",
                r"_\1",
                cls.__name__,
            ).lower().strip("_")
            # Remove trailing "_tool" if present for cleaner names
            if cls.name.endswith("_tool"):
                cls.name = cls.name[:-5]

        # Auto-generate description from docstring
        if not cls.description and cls.__doc__:
            cls.description = textwrap.dedent(cls.__doc__).strip()

        # Auto-generate parameters_schema from _arun signature
        if cls.parameters_schema is None and hasattr(cls, "_arun"):
            cls.parameters_schema = _generate_schema_from_method(cls._arun)

    @abc.abstractmethod
    async def _arun(self, **kwargs: Any) -> str:
        """
        Execute the tool asynchronously.

        Subclasses must implement this method. The keyword arguments
        should match the parameters defined in parameters_schema.

        Returns:
            The tool's result as a string.
        """
        ...

    def to_langchain_tool(self) -> Any:
        """
        Convert this BaseTool into a LangChain-compatible Tool object.

        This is a bridge method that allows the new BaseTool system to work
        with the existing LLMCompiler engine which expects LangChain Tool objects.

        Returns:
            A Tool object compatible with the LLMCompiler.
        """
        return create_langchain_tool(self)

    def get_tool_prompt_entry(self) -> str:
        """
        Generate a formatted prompt entry for this tool, suitable for
        inclusion in an LLM system prompt.

        Returns:
            A string describing the tool's name, signature, and purpose.
        """
        params = []
        if self.parameters_schema and "properties" in self.parameters_schema:
            for param_name, param_info in self.parameters_schema["properties"].items():
                param_type = param_info.get("type", "string")
                params.append(f"{param_name}: {param_type}")

        params_str = ", ".join(params)
        return f"{self.name}({params_str}) -> str\n - {self.description}"
