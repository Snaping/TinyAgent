"""MacOS Spotlight Search tool using mdfind."""
from __future__ import annotations

import difflib
import os
import subprocess
from typing import ClassVar, Optional

from src.tools.base import BaseTool
from src.tools.registry import register_tool
from src.tools.macos.apple_script_runner import ensure_macos, run_command


class MacOSSpotlightService:
    """MacOS implementation of ISpotlightService using mdfind."""

    def open(self, name_or_path: str) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        if name_or_path.startswith("/") and os.path.exists(name_or_path):
            try:
                subprocess.run(["open", name_or_path])
                return name_or_path
            except Exception as e:
                return f"Error opening file: {e}"

        # Exact match
        stdout, _ = run_command(["mdfind", f"kMDItemDisplayName == '{name_or_path}'"])
        if stdout:
            paths = stdout.strip().split("\n")
            if paths and paths[0]:
                subprocess.run(["open", paths[0]])
                return paths[0]

        # Fuzzy match
        stdout, _ = run_command(["mdfind", name_or_path])
        paths = stdout.strip().split("\n") if stdout else []
        if paths:
            best = difflib.get_close_matches(name_or_path, paths, n=1, cutoff=0.0)
            if best:
                _, stderr = run_command(["open", best[0]])
                if stderr:
                    return f"Error: {stderr}"
                return best[0]
            return "No file found after fuzzy matching."
        return "No file found with exact or fuzzy name."


@register_tool
class OpenAndGetFilePathTool(BaseTool):
    """Search for and open a file by name using Spotlight Search.
    Returns the file path of the opened file."""

    name: ClassVar[str] = "open_and_get_file_path"

    def __init__(self, spotlight_service: Optional[object] = None) -> None:
        self._service = spotlight_service or MacOSSpotlightService()

    async def _arun(self, file_name: str) -> str:
        return self._service.open(file_name)


@register_tool
class SummarizePDFTool(BaseTool):
    """Summarize the content of a PDF file.
    Must be called AFTER open_and_get_file_path to get the PDF file path."""

    name: ClassVar[str] = "summarize_pdf"

    def __init__(
        self,
        pdf_summarizer_agent: Optional[object] = None,
        spotlight_service: Optional[object] = None,
    ) -> None:
        self._agent = pdf_summarizer_agent
        self._spotlight = spotlight_service or MacOSSpotlightService()

    async def _arun(self, pdf_path: str) -> str:
        # Resolve path if not a direct file path
        if not os.path.exists(pdf_path):
            pdf_path = self._spotlight.open(pdf_path)

        if self._agent:
            return await self._agent(pdf_path)
        return "PDF summarizer agent not available."
