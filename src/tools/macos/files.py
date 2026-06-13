"""File-search tools."""
from __future__ import annotations

from src.tools.macos._helpers import MacOSTool
from src.tools.registry import register_tool


@register_tool
class OpenAndGetFilePathTool(MacOSTool):
    """open_and_get_file_path(file_name: str) -> str
     - Opens the file and returns its path.
    """

    async def arun(self, file_name: str) -> str:
        return self._get_adapter().spotlight.open(file_name)
