"""Abstract base class for TinyAgent tools.

A :class:`BaseTool` subclass only needs to implement the asynchronous
:meth:`BaseTool.arun` method. The tool's ``name``, ``description`` and the JSON
Schema for its input arguments are derived automatically from the class:

* ``name``        -> snake_case of the class name, with a trailing ``Tool``
                     suffix stripped (overridable by setting ``name`` in the body).
* ``description`` -> the class docstring (overridable by setting ``description``).
* JSON Schema     -> generated from the type-annotated signature of ``arun``.

This base is intentionally free of any LangChain / heavyweight dependency so the
core framework stays import-light and portable. Interop with the legacy
LangChain ``LLMCompiler`` pipeline is provided lazily by
:meth:`BaseTool.to_langchain_tool`.
"""
from __future__ import annotations

import abc
import inspect
import re
from typing import Any

from pydantic import BaseModel, create_model

_TOOL_SUFFIX = "Tool"


def _strip_tool_suffix(class_name: str) -> str:
    if class_name.endswith(_TOOL_SUFFIX) and len(class_name) > len(_TOOL_SUFFIX):
        return class_name[: -len(_TOOL_SUFFIX)]
    return class_name


def _camel_to_snake(name: str) -> str:
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def _type_name(annotation: Any) -> str:
    if annotation is inspect.Parameter.empty:
        return "str"
    return getattr(annotation, "__name__", None) or str(annotation).replace(
        "typing.", ""
    )


class BaseTool(abc.ABC):
    """Abstract tool with auto-generated metadata.

    Subclasses implement :meth:`arun`. Set the class attributes ``name`` and/or
    ``description`` to override the auto-derived values.
    """

    #: Tool name. Auto-derived from the class name if left empty.
    name: str = ""
    #: Human-readable description. Auto-derived from the docstring if left empty.
    description: str = ""

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if not cls.__dict__.get("name"):
            cls.name = _camel_to_snake(_strip_tool_suffix(cls.__name__))
        if not cls.__dict__.get("description"):
            cls.description = (cls.__doc__ or "").strip()
        # Reset the per-class schema cache so it is recomputed for this subclass.
        cls._args_schema_cache = None

    _args_schema_cache: type[BaseModel] | None = None

    # --- Schema generation ---

    @classmethod
    def get_args_schema(cls) -> type[BaseModel]:
        """Return a Pydantic model describing ``arun``'s arguments."""
        if cls.__dict__.get("_args_schema_cache") is not None:
            return cls._args_schema_cache  # type: ignore[return-value]

        signature = inspect.signature(cls.arun)
        fields: dict[str, Any] = {}
        for param_name, param in signature.parameters.items():
            if param_name == "self":
                continue
            if param.kind in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            ):
                continue
            annotation = (
                param.annotation
                if param.annotation is not inspect.Parameter.empty
                else str
            )
            default = (
                param.default if param.default is not inspect.Parameter.empty else ...
            )
            fields[param_name] = (annotation, default)

        model = create_model(f"{cls.__name__}Args", **fields)
        cls._args_schema_cache = model
        return model

    @classmethod
    def get_json_schema(cls) -> dict[str, Any]:
        """Return the JSON Schema for the tool's input arguments."""
        return cls.get_args_schema().model_json_schema()

    # --- Prompt rendering ---

    def get_tool_prompt_entry(self) -> str:
        """Return the prompt block describing this tool (name, signature, docs)."""
        signature = inspect.signature(type(self).arun)
        params = []
        for param_name, param in signature.parameters.items():
            if param_name == "self":
                continue
            if param.kind in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            ):
                continue
            params.append(f"{param_name}: {_type_name(param.annotation)}")
        signature_str = ", ".join(params)
        header = f"{self.name}({signature_str}) -> str"
        if self.description:
            return f"{header}\n{self.description}"
        return header

    # --- LangChain interop (lazy, optional) ---

    def to_langchain_tool(self) -> Any:
        """Convert this tool into a LangChain-compatible ``Tool``.

        Imports LangChain lazily so the core framework does not depend on it.
        Raises :class:`ImportError` if LangChain is not installed.
        """
        from src.tools._langchain_bridge import to_langchain_tool

        return to_langchain_tool(self)

    # --- Execution ---

    @abc.abstractmethod
    async def arun(self, *args: Any, **kwargs: Any) -> str:
        """Execute the tool asynchronously and return a string result."""
        raise NotImplementedError
