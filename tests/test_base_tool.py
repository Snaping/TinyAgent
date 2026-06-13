"""Tests for BaseTool abstract class."""
import pytest

from src.tools.base import BaseTool


class TestBaseToolAutoGeneration:
    """Test auto-generation of name, description, and schema."""

    def test_auto_name_from_class_name(self):
        """Test that name is auto-generated from CamelCase class name."""

        class MyCustomTool(BaseTool):
            async def _arun(self) -> str:
                return "ok"

        assert MyCustomTool.name == "my_custom"

    def test_auto_name_strips_tool_suffix(self):
        """Test that '_tool' suffix is stripped from auto-generated names."""

        class SearchTool(BaseTool):
            async def _arun(self) -> str:
                return "ok"

        assert SearchTool.name == "search"

    def test_explicit_name_overrides_auto(self):
        """Test that explicit name overrides auto-generation."""

        class SomeTool(BaseTool):
            name = "explicit_name"

            async def _arun(self) -> str:
                return "ok"

        assert SomeTool.name == "explicit_name"

    def test_auto_description_from_docstring(self):
        """Test that description is taken from the class docstring."""

        class DocTool(BaseTool):
            """This is the tool description."""

            async def _arun(self) -> str:
                return "ok"

        assert DocTool.description == "This is the tool description."

    def test_auto_schema_from_arun_signature(self):
        """Test that parameters_schema is generated from _arun signature."""

        class SchemaTool(BaseTool):
            async def _arun(self, query: str, count: int, verbose: bool = False) -> str:
                return "ok"

        schema = SchemaTool.parameters_schema
        assert schema is not None
        assert schema["type"] == "object"
        assert "query" in schema["properties"]
        assert "count" in schema["properties"]
        assert "verbose" in schema["properties"]
        assert schema["properties"]["query"]["type"] == "string"
        assert schema["properties"]["count"]["type"] == "integer"
        assert schema["properties"]["verbose"]["type"] == "boolean"
        # query and count are required, verbose has a default
        assert "query" in schema["required"]
        assert "count" in schema["required"]
        assert "verbose" not in schema.get("required", [])

    def test_schema_with_list_type(self):
        """Test schema generation with list type annotation."""

        class ListTool(BaseTool):
            async def _arun(self, items: list[str]) -> str:
                return "ok"

        schema = ListTool.parameters_schema
        assert schema["properties"]["items"]["type"] == "array"
        assert schema["properties"]["items"]["items"]["type"] == "string"


class TestBaseToolExecution:
    """Test tool execution and LangChain bridge."""

    @pytest.mark.asyncio
    async def test_arun_execution(self):
        """Test that _arun executes correctly."""

        class ExecTool(BaseTool):
            async def _arun(self, x: str) -> str:
                return f"result: {x}"

        tool = ExecTool()
        result = await tool._arun(x="hello")
        assert result == "result: hello"

    def test_to_langchain_tool(self):
        """Test conversion to LangChain Tool object."""
        pytest.importorskip("langchain")

        class BridgeTool(BaseTool):
            """A bridge test tool."""

            name = "bridge_test"

            async def _arun(self, input: str) -> str:
                return f"bridged: {input}"

        instance = BridgeTool()
        lc_tool = instance.to_langchain_tool()

        assert lc_tool.name == "bridge_test"
        assert "bridge_test" in lc_tool.description

    def test_get_tool_prompt_entry(self):
        """Test prompt entry generation."""

        class PromptEntryTool(BaseTool):
            """Does something useful."""

            name = "prompt_entry"

            async def _arun(self, query: str, limit: int = 10) -> str:
                return "ok"

        instance = PromptEntryTool()
        entry = instance.get_tool_prompt_entry()
        assert "prompt_entry" in entry
        assert "query: string" in entry
        assert "limit: integer" in entry
        assert "Does something useful." in entry


class TestBaseToolAbstract:
    """Test that BaseTool enforces the abstract contract."""

    def test_cannot_instantiate_base(self):
        """BaseTool cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseTool()
