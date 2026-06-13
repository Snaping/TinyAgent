"""Tests for :mod:`src.tools.registry`.

Exercises the ``register_tool`` decorator, the registry's CRUD/introspection
surface, filesystem discovery, and the (optional) LangChain conversion path. The
global ``registry`` singleton is cleared before each test by the autouse fixture
in ``conftest.py``.
"""
from __future__ import annotations

import pytest

from src.tools.base import BaseTool
from src.tools.registry import register_tool, registry


class TestRegisterTool:
    def test_register_basic_tool(self):
        @register_tool
        class AlphaTool(BaseTool):
            async def arun(self) -> str:
                return "a"

        assert registry.get_tool_by_name("alpha").name == "alpha"

    def test_register_with_custom_name(self):
        @register_tool(name="custom")
        class BetaTool(BaseTool):
            async def arun(self) -> str:
                return "b"

        assert registry.get_tool_by_name("custom").name == "custom"

    def test_register_duplicate_raises(self):
        class GammaTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(GammaTool)
        with pytest.raises(ValueError):
            registry.register(GammaTool)

    def test_register_non_basetool_raises(self):
        class NotATool:
            pass

        with pytest.raises(TypeError):
            registry.register(NotATool)  # type: ignore[arg-type]

    def test_unregister_tool(self):
        class DeltaTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(DeltaTool)
        registry.unregister("delta")
        with pytest.raises(KeyError):
            registry.get_tool_by_name("delta")

    def test_unregister_nonexistent(self):
        with pytest.raises(KeyError):
            registry.unregister("does_not_exist")


class TestToolRegistry:
    def test_clear_registry(self):
        class EpsilonTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(EpsilonTool)
        registry.clear()
        assert registry.get_all_tools() == []

    def test_get_all_tools(self):
        class OneTool(BaseTool):
            async def arun(self) -> str:
                return ""

        class TwoTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(OneTool)
        registry.register(TwoTool)
        tools = registry.get_all_tools()
        assert len(tools) == 2
        assert all(isinstance(t, BaseTool) for t in tools)
        assert {t.name for t in tools} == {"one", "two"}

    def test_get_registered_classes(self):
        class PickerTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(PickerTool)
        assert PickerTool in registry.get_registered_classes()

    def test_get_tool_by_name(self):
        class FetchTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(FetchTool)
        tool = registry.get_tool_by_name("fetch")
        assert isinstance(tool, FetchTool)
        assert tool.name == "fetch"

    def test_get_tools_prompt(self):
        class AaaTool(BaseTool):
            """Does aaa."""

            async def arun(self, x: str) -> str:
                return ""

        class BbbTool(BaseTool):
            """Does bbb."""

            async def arun(self, y: int) -> str:
                return ""

        registry.register(AaaTool)
        registry.register(BbbTool)
        prompt = registry.get_tools_prompt()
        assert "aaa(x: str) -> str" in prompt
        assert "bbb(y: int) -> str" in prompt
        assert "Does aaa." in prompt

    def test_get_langchain_tools(self):
        pytest.importorskip("langchain")

        class LcOneTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(LcOneTool)
        assert len(registry.get_langchain_tools()) == 1

    def test_get_langchain_tools_with_filter(self):
        pytest.importorskip("langchain")

        class LcATool(BaseTool):
            async def arun(self) -> str:
                return ""

        class LcBTool(BaseTool):
            async def arun(self) -> str:
                return ""

        registry.register(LcATool)
        registry.register(LcBTool)
        lc = registry.get_langchain_tools(names=["lc_a"])
        assert len(lc) == 1
        assert lc[0].name == "lc_a"

    def test_discover_and_load_filesystem(self, tmp_path, monkeypatch):
        pkg = tmp_path / "demo_pkg_for_discovery"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "widget.py").write_text(
            "from src.tools.base import BaseTool\n"
            "from src.tools.registry import register_tool\n"
            "\n"
            "@register_tool\n"
            "class WidgetTool(BaseTool):\n"
            '    """A discovered widget."""\n'
            "    async def arun(self) -> str:\n"
            "        return 'w'\n"
        )
        # Underscore-prefixed modules must be skipped by discovery; importing
        # this one would raise and fail the test.
        (pkg / "_private.py").write_text(
            "raise AssertionError('underscore modules should not be imported')\n"
        )
        monkeypatch.syspath_prepend(str(tmp_path))

        registry.discover_and_load("demo_pkg_for_discovery")

        assert "widget" in {t.name for t in registry.get_all_tools()}
