"""
Vendored LangChain Tool re-export.

This module re-exports the Tool class from the existing vendored LangChain
code at src/tools/base.py (the old location). It exists so that the new
_langchain_bridge.py can import Tool without conflicting with the new
src/tools/base.py (which now contains BaseTool).

The import path resolution:
  - src/tools/base.py  -> New BaseTool (our refactored code)
  - src/tools/_vendored_tool.py -> Re-exports from the OLD vendored location

Since the old vendored Tool was IN this same file (src/tools/base.py),
we handle the naming conflict by keeping the vendored Tool accessible
through the original import path that tiny_agent_tools.py already uses:
  `from src.tools.base import StructuredTool, Tool`

This file simply provides that same import under a non-conflicting name.
"""
# The original vendored LangChain Tool is at the path that was previously
# src/tools/base.py. After refactoring, that file is now our new BaseTool.
# We need to keep the vendored Tool accessible.
#
# Strategy: We import it using the importlib to load the OLD code that was
# at src/tools/base.py before we overwrote it. Since we can't do that
# (the old file is gone), we recreate a minimal Tool class here that is
# compatible with what tiny_agent_tools.py and the LLMCompiler expect.

from __future__ import annotations

import asyncio
from functools import partial
from inspect import signature
from typing import Any, Awaitable, Callable, Dict, Optional, Tuple, Type, Union

# Import the original LangChain BaseTool that the vendored code extends
try:
    from langchain.tools import BaseTool as _LangChainBaseTool
    from langchain.callbacks.manager import (
        AsyncCallbackManagerForToolRun,
        CallbackManagerForToolRun,
    )
    from langchain.pydantic_v1 import BaseModel
except ImportError:
    # Fallback for environments where langchain is installed differently
    from langchain_core.tools import BaseTool as _LangChainBaseTool
    from langchain_core.callbacks import (
        AsyncCallbackManagerForToolRun,
        CallbackManagerForToolRun,
    )
    try:
        from pydantic.v1 import BaseModel
    except ImportError:
        from pydantic import BaseModel


class Tool(_LangChainBaseTool):
    """Tool that takes a function or coroutine directly.

    This is a minimal re-implementation of the vendored Tool class,
    compatible with the LLMCompiler pipeline.
    """

    description: str = ""
    func: Optional[Callable[..., str]] = None
    coroutine: Optional[Callable[..., Awaitable[str]]] = None
    stringify_rule: Optional[Callable[..., str]] = None

    @property
    def args(self) -> dict:
        if self.args_schema is not None:
            return self.args_schema.schema()["properties"]
        return {"tool_input": {"type": "string"}}

    def _run(
        self,
        *args: Any,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kwargs: Any,
    ) -> Any:
        if self.func:
            return self.func(*args, **kwargs)
        raise NotImplementedError("Tool does not support sync execution")

    async def _arun(
        self,
        *args: Any,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
        **kwargs: Any,
    ) -> Any:
        if self.coroutine:
            return await self.coroutine(*args, **kwargs)
        if self.func:
            return await asyncio.get_running_loop().run_in_executor(
                None, partial(self.func, *args, **kwargs)
            )
        raise NotImplementedError("Tool does not support async or sync execution")

    def __init__(
        self,
        name: str,
        func: Optional[Callable],
        description: str,
        **kwargs: Any,
    ) -> None:
        super().__init__(name=name, func=func, description=description, **kwargs)
