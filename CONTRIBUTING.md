# Contributing to TinyAgent

This document describes the modular architecture and the two most common
extension tasks: **adding a tool** and **adding support for a new operating
system**.

## Architecture

The codebase is organized into small, single-responsibility layers under `src/`:

| Layer | Package | Responsibility |
| --- | --- | --- |
| Config | `src/config/` | `enums.py` (`ModelType`, `App`, `AgentType`, `TransportationOptions`) and `settings.py` (Pydantic `Settings`, env/`.env` driven). |
| Agents | `src/core/` | `BaseAgent` (ABC) and `MainAgent`, which delegates to the legacy pipeline lazily. |
| LLM | `src/llm/` | `BaseLLMClient` (ABC + `create()` factory) and the `OpenAIClient` / `AzureClient` / `LocalClient` implementations. |
| Interfaces | `src/interfaces/` | One `I*Service` ABC per app capability (mail, calendar, contacts, notes, reminders, sms, maps, spotlight). |
| Platforms | `src/platforms/` | `PlatformAdapter` (ABC) bundling one service implementation per interface; `get_platform_adapter()` selects by `sys.platform`. |
| Tools | `src/tools/` | `BaseTool` (ABC), the `ToolRegistry`, and the lazy LangChain bridge. |
| Tool impls | `src/tools/macos/` | Concrete `@register_tool` tools, one module per app. |

### Layering rule

The config, agent-base, tool-base, registry, LLM, interface, and platform layers
are **LangChain-free** and depend only on the standard library and Pydantic. This
keeps imports fast and lets the test suite run without LangChain or `torch`
installed. The only LangChain-touching paths (`BaseTool.to_langchain_tool`,
`ToolRegistry.get_langchain_tools`, and each LLM client's `get_langchain_llm` /
`get_embedding_model`) import LangChain **lazily, inside the method**, so they
only require it when actually called.

## Running the tests

```bash
pip install -r requirements.txt
python -m pytest
```

LangChain is optional: tests that exercise the LangChain bridge use
`pytest.importorskip("langchain")` and are skipped cleanly when it is absent.

## Adding a tool

A tool is a `BaseTool` subclass that implements the async `arun` method. Its
`name`, `description`, and JSON argument schema are derived automatically:

* `name` &rarr; snake_case of the class name with a trailing `Tool` stripped
  (override by setting `name` in the class body).
* `description` &rarr; the class docstring.
* JSON schema &rarr; generated from the type-annotated `arun` signature.

Tools depend on an `I*Service` interface (never on OS-specific code) and resolve
it from the platform adapter. Subclass `MacOSTool` (or any future
`<OS>Tool` helper) to get adapter resolution, or accept an injected service for
testing.

```python
# src/tools/macos/example.py
from __future__ import annotations

from src.tools.macos._helpers import MacOSTool
from src.tools.registry import register_tool


@register_tool
class GetBatteryLevelTool(MacOSTool):
    """get_battery_level() -> str
     - Returns the current battery percentage.
    """

    async def arun(self) -> str:
        # Resolve a service from the platform adapter; never call OS APIs directly.
        adapter = self._get_adapter()
        return adapter.spotlight.open("battery")  # illustrative
```

The `@register_tool` decorator adds the class to the global registry. Because
`src/tools/macos/__init__.py` imports every module in the package,
`ToolRegistry.discover_and_load("src.tools.macos")` will import your module and
fire the decorator. Add new modules to that `__init__.py` import list so they are
discovered.

`register_tool` also supports an explicit name:

```python
@register_tool(name="custom_name")
class SomethingTool(MacOSTool):
    ...
```

## Adding a new OS

Porting TinyAgent to another operating system (e.g. Windows) means implementing
the service interfaces, bundling them in a `PlatformAdapter`, and wiring that
adapter into `get_platform_adapter`. No tool code changes.

### 1. Implement the service interfaces

Provide a concrete class for each ABC in `src/interfaces/` (`IMailService`,
`ICalendarService`, `IContactsService`, `INotesService`, `IRemindersService`,
`ISMSService`, `IMapsService`, `ISpotlightService`). Consult each interface
module for the exact method signatures. For example:

```python
# src/platforms/windows_services.py
from __future__ import annotations

from src.interfaces.contacts import IContactsService
from src.interfaces.spotlight import ISpotlightService


class WindowsContactsService(IContactsService):
    def get_phone_number(self, contact_name: str) -> str:
        ...  # query the Windows People app / contacts store

    def get_email_address(self, contact_name: str) -> str:
        ...


class WindowsSpotlightService(ISpotlightService):
    def open(self, file_name: str) -> str:
        ...  # use Windows Search to locate and open the file

# ...implement the remaining six services analogously.
```

### 2. Bundle them in a `PlatformAdapter`

```python
# src/platforms/windows.py
from __future__ import annotations

from src.interfaces.contacts import IContactsService
from src.interfaces.spotlight import ISpotlightService
# ...import the remaining interfaces...
from src.platforms.base import PlatformAdapter
from src.platforms.windows_services import (
    WindowsContactsService,
    WindowsSpotlightService,
    # ...the remaining service classes...
)


class WindowsAdapter(PlatformAdapter):
    name = "windows"

    @property
    def contacts(self) -> IContactsService:
        return WindowsContactsService()

    @property
    def spotlight(self) -> ISpotlightService:
        return WindowsSpotlightService()

    # Implement mail, calendar, notes, reminders, sms, and maps the same way.
    # All eight properties are abstract on PlatformAdapter, so the class will
    # not instantiate until every one is provided.
```

### 3. Register the adapter

Add a branch to `get_platform_adapter` in `src/platforms/__init__.py`,
selecting on `sys.platform` (Windows reports `"win32"`):

```python
if platform == "win32":
    from src.platforms.windows import WindowsAdapter

    return WindowsAdapter()
```

Once registered, every existing tool works on the new OS unchanged, because tools
only ever talk to the interfaces through `get_platform_adapter()`.

## Configuration

All runtime configuration lives in `Settings` (`src/config/settings.py`) and is
read from environment variables (prefix `TINYAGENT_`) and an optional `.env`
file. See `.env.example` for the full list of variables and their defaults.
