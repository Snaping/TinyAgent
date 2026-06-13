"""Tests for :class:`src.tools.base.BaseTool`.

Covers the abstract contract, the auto-generated ``name``/``description``/JSON
schema, prompt rendering, execution, and the (optional) LangChain conversion.
"""
from __future__ import annotations

import pytest

from src.tools.base import BaseTool


class TestBaseToolAbstract:
    def test_cannot_instantiate_base(self):
        # ``arun`` is abstract, so BaseTool itself cannot be instantiated.
        with pytest.raises(TypeError):
            BaseTool()  # type: ignore[abstract]


class TestBaseToolAutoGeneration:
    def test_auto_name_from_class_name(self):
        class GetWeather(BaseTool):
            async def arun(self) -> str:
                return ""

        assert GetWeather.name == "get_weather"

    def test_auto_name_strips_tool_suffix(self):
        class SendMessageTool(BaseTool):
            async def arun(self) -> str:
                return ""

        assert SendMessageTool.name == "send_message"

    def test_auto_description_from_docstring(self):
        class DoThingTool(BaseTool):
            """This is the description."""

            async def arun(self) -> str:
                return ""

        assert DoThingTool.description == "This is the description."

    def test_explicit_name_overrides_auto(self):
        class WeirdTool(BaseTool):
            name = "custom_name"

            async def arun(self) -> str:
                return ""

        assert WeirdTool.name == "custom_name"

    def test_auto_schema_from_arun_signature(self):
        class LookupTool(BaseTool):
            async def arun(self, city: str, days: int) -> str:
                return ""

        schema = LookupTool.get_json_schema()
        props = schema["properties"]
        assert props["city"]["type"] == "string"
        assert props["days"]["type"] == "integer"
        assert set(schema["required"]) == {"city", "days"}

    def test_schema_with_list_type(self):
        class BatchTool(BaseTool):
            async def arun(self, items: list[str]) -> str:
                return ""

        schema = BatchTool.get_json_schema()
        items_prop = schema["properties"]["items"]
        assert items_prop["type"] == "array"
        assert items_prop["items"]["type"] == "string"


class TestBaseToolExecution:
    async def test_arun_execution(self):
        class EchoTool(BaseTool):
            async def arun(self, value: str) -> str:
                return f"echo:{value}"

        result = await EchoTool().arun(value="hi")
        assert result == "echo:hi"

    def test_get_tool_prompt_entry(self):
        class GreetTool(BaseTool):
            """Greets someone by name."""

            async def arun(self, name: str) -> str:
                return ""

        entry = GreetTool().get_tool_prompt_entry()
        assert entry.startswith("greet(name: str) -> str")
        assert "Greets someone by name." in entry

    def test_to_langchain_tool(self):
        pytest.importorskip("langchain")

        class PingTool(BaseTool):
            """Pings."""

            async def arun(self) -> str:
                return "pong"

        lc_tool = PingTool().to_langchain_tool()
        assert lc_tool.name == "ping"
        assert "Pings." in lc_tool.description
