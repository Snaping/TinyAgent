"""Shared test fixtures."""
import pytest


@pytest.fixture
def sample_tool_class():
    """Create a sample BaseTool subclass for testing."""
    from src.tools.base import BaseTool

    class SampleTool(BaseTool):
        """A sample tool for testing purposes."""

        async def _arun(self, query: str, count: int = 1) -> str:
            return f"Processed {count}x: {query}"

    return SampleTool


@pytest.fixture
def registered_tools():
    """Provide a clean registry state."""
    from src.tools.registry import clear_registry
    clear_registry()
    yield
    clear_registry()
