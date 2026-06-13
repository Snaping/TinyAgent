"""Tests for the ToolRegistry and @register_tool decorator."""
import pytest

from src.tools.base import BaseTool
from src.tools.registry import (
    ToolRegistry,
    register_tool,
    clear_registry,
    unregister_tool,
    _REGISTRY,
)


class TestRegisterTool:
    """Test the @register_tool decorator."""

    def setup_method(self):
        clear_registry()

    def teardown_method(self):
        clear_registry()

    def test_register_basic_tool(self):
        """Test that a basic tool class is registered correctly."""

        @register_tool
        class TestTool(BaseTool):
            """A test tool."""

            async def _arun(self, query: str) -> str:
                return query

        assert "test" in _REGISTRY
        assert _REGISTRY["test"] is TestTool

    def test_register_with_custom_name(self):
        """Test registration with an explicit name."""

        @register_tool
        class MyCustomTool(BaseTool):
            """Custom named tool."""

            name = "my_custom_name"

            async def _arun(self) -> str:
                return "ok"

        assert "my_custom_name" in _REGISTRY
        assert "my_custom_tool" not in _REGISTRY

    def test_register_duplicate_raises(self):
        """Test that registering a duplicate name raises ValueError."""

        @register_tool
        class ToolA(BaseTool):
            """First tool."""

            name = "duplicate_name"

            async def _arun(self) -> str:
                return "a"

        with pytest.raises(ValueError, match="already registered"):

            @register_tool
            class ToolB(BaseTool):
                """Second tool."""

                name = "duplicate_name"

                async def _arun(self) -> str:
                    return "b"

    def test_register_non_basetool_raises(self):
        """Test that registering a non-BaseTool class raises TypeError."""
        with pytest.raises(TypeError, match="must be a subclass of BaseTool"):

            @register_tool
            class NotATool:
                pass

    def test_unregister_tool(self):
        """Test removing a tool from the registry."""

        @register_tool
        class RemoveMe(BaseTool):
            """Tool to remove."""

            name = "remove_me"

            async def _arun(self) -> str:
                return "ok"

        assert "remove_me" in _REGISTRY
        unregister_tool("remove_me")
        assert "remove_me" not in _REGISTRY

    def test_unregister_nonexistent(self):
        """Unregistering a non-existent tool should not raise."""
        unregister_tool("does_not_exist")


class TestToolRegistry:
    """Test the ToolRegistry manager class."""

    def setup_method(self):
        clear_registry()

    def teardown_method(self):
        clear_registry()

    def test_get_registered_classes(self):
        """Test getting all registered classes."""

        @register_tool
        class ToolA(BaseTool):
            """Tool A."""

            name = "tool_a"

            async def _arun(self) -> str:
                return "a"

        @register_tool
        class ToolB(BaseTool):
            """Tool B."""

            name = "tool_b"

            async def _arun(self) -> str:
                return "b"

        classes = ToolRegistry.get_registered_classes()
        assert "tool_a" in classes
        assert "tool_b" in classes
        assert len(classes) == 2

    def test_get_all_tools(self):
        """Test instantiating all registered tools."""

        @register_tool
        class SimpleTool(BaseTool):
            """Simple tool."""

            name = "simple"

            async def _arun(self) -> str:
                return "ok"

        tools = ToolRegistry.get_all_tools()
        assert len(tools) == 1
        assert isinstance(tools[0], SimpleTool)

    def test_get_tool_by_name(self):
        """Test getting a specific tool by name."""

        @register_tool
        class NamedTool(BaseTool):
            """Named tool."""

            name = "named"

            async def _arun(self) -> str:
                return "named"

        tool = ToolRegistry.get_tool_by_name("named")
        assert tool is not None
        assert isinstance(tool, NamedTool)

        missing = ToolRegistry.get_tool_by_name("nonexistent")
        assert missing is None

    def test_get_tools_prompt(self):
        """Test generating the tools prompt string."""

        @register_tool
        class PromptTool(BaseTool):
            """A tool for prompt testing."""

            name = "prompt_tool"

            async def _arun(self, query: str, limit: int = 10) -> str:
                return query

        prompt = ToolRegistry.get_tools_prompt()
        assert "prompt_tool" in prompt
        assert "query: string" in prompt
        assert "limit: integer" in prompt
        assert "A tool for prompt testing" in prompt

    def test_discover_and_load_filesystem(self, tmp_path):
        """Test loading tools from a directory."""
        # Create a temporary tool module
        tool_file = tmp_path / "temp_tool.py"
        tool_file.write_text(
            """
from src.tools.base import BaseTool
from src.tools.registry import register_tool

@register_tool
class DiscoveredTool(BaseTool):
    \"\"\"A discovered tool.\"\"\"
    name = "discovered"

    async def _arun(self) -> str:
        return "discovered"
"""
        )

        count = ToolRegistry.discover_and_load(str(tmp_path))
        assert count == 1
        assert "discovered" in _REGISTRY

    def test_get_langchain_tools(self):
        """Test converting registered tools to LangChain Tool objects."""
        pytest.importorskip("langchain")

        @register_tool
        class LCTool(BaseTool):
            """LangChain bridge tool."""

            name = "lc_tool"

            async def _arun(self, x: str) -> str:
                return x

        lc_tools = ToolRegistry.get_langchain_tools()
        assert len(lc_tools) == 1
        assert lc_tools[0].name == "lc_tool"

    def test_get_langchain_tools_with_filter(self):
        """Test filtering LangChain tools by name."""
        pytest.importorskip("langchain")

        @register_tool
        class FilterA(BaseTool):
            """Filter A."""

            name = "filter_a"

            async def _arun(self) -> str:
                return "a"

        @register_tool
        class FilterB(BaseTool):
            """Filter B."""

            name = "filter_b"

            async def _arun(self) -> str:
                return "b"

        lc_tools = ToolRegistry.get_langchain_tools(filter_names={"filter_a"})
        assert len(lc_tools) == 1
        assert lc_tools[0].name == "filter_a"

    def test_clear_registry(self):
        """Test clearing the entire registry."""

        @register_tool
        class ClearTool(BaseTool):
            """Tool to clear."""

            name = "clear_tool"

            async def _arun(self) -> str:
                return "ok"

        assert len(_REGISTRY) > 0
        clear_registry()
        assert len(_REGISTRY) == 0
