# Contributing to TinyAgent

Thank you for your interest in contributing to TinyAgent! This guide explains how to extend the framework with new platform support, tools, and LLM providers.

## Architecture Overview

TinyAgent is built on a modular, platform-agnostic architecture:

```
TinyAgent/
├── src/
│   ├── core/                    # Agent abstractions
│   │   ├── base_agent.py        # BaseAgent ABC
│   │   └── main_agent.py        # MainAgent orchestrator
│   ├── config/                  # Configuration
│   │   └── settings.py          # Pydantic Settings (.env-based)
│   ├── tools/                   # Tool framework
│   │   ├── base.py              # BaseTool ABC (auto name/schema/description)
│   │   ├── registry.py          # ToolRegistry + @register_tool decorator
│   │   └── macos/               # MacOS-specific tool implementations
│   ├── interfaces/              # Service interfaces (Protocol-based)
│   │   ├── mail.py              # IMailService
│   │   ├── calendar.py          # ICalendarService
│   │   ├── contacts.py          # IContactsService
│   │   ├── notes.py             # INotesService
│   │   ├── reminders.py         # IRemindersService
│   │   ├── sms.py               # ISMSService
│   │   ├── maps.py              # IMapsService
│   │   └── spotlight.py         # ISpotlightService
│   ├── llm/                     # LLM client abstraction
│   │   ├── base.py              # BaseLLMClient ABC
│   │   ├── openai_client.py     # OpenAI API
│   │   ├── azure_client.py      # Azure OpenAI
│   │   └── local_client.py      # Local servers (LM Studio, vLLM, etc.)
│   ├── llm_compiler/            # Core planning engine (unchanged)
│   └── tiny_agent/              # Application layer + backward-compat shims
```

### Key Concepts

- **BaseAgent**: Abstract base class for all agents. `MainAgent` orchestrates the pipeline; `SubAgent` handles specialized tasks.
- **BaseTool**: Abstract base class for tools. Name, description, and JSON Schema are auto-generated from class metadata.
- **@register_tool**: Decorator that auto-registers tools in the global `ToolRegistry`.
- **Service Interfaces**: `Protocol`-based contracts (e.g., `IMailService`) that platform implementations must satisfy.
- **BaseLLMClient**: Abstract LLM client with factory method `from_settings()`.

---

## Adding a New Platform (e.g., Windows)

To support a new operating system, you need to create a **PlatformAdapter** — a set of service implementations and registered tools for that platform.

### Step 1: Create the Platform Directory

```
src/tools/windows/
├── __init__.py
├── calendar.py       # Windows Calendar (Outlook COM API or Windows Calendar)
├── contacts.py       # Windows Contacts (Outlook or People app)
├── mail.py           # Windows Mail (Outlook or Mail app)
├── notes.py          # Notes (OneNote, Sticky Notes, or Notepad)
├── reminders.py      # Reminders (Microsoft To Do or Tasks)
├── sms.py            # SMS (Phone Link or alternative)
├── spotlight.py      # File search (Windows Search / Everything)
└── maps.py           # Maps (Bing Maps or Google Maps in browser)
```

### Step 2: Implement Service Interfaces

Each platform service must satisfy the corresponding `Protocol` from `src/interfaces/`. You don't need to inherit — just match the method signatures.

**Example: Windows Mail Service (`src/tools/windows/mail.py`)**

```python
from typing import Optional
import win32com.client  # Outlook COM API

from src.tools.base import BaseTool
from src.tools.registry import register_tool


class WindowsMailService:
    """Windows implementation of IMailService using Outlook COM API."""

    def __init__(self):
        self.outlook = win32com.client.Dispatch("Outlook.Application")

    def compose_email(
        self,
        recipients: list[str],
        subject: str,
        content: str,
        attachments: list[str],
        cc: list[str],
    ) -> str:
        mail = self.outlook.CreateItem(0)  # olMailItem
        mail.Subject = subject
        mail.HTMLBody = content
        for r in recipients:
            mail.Recipients.Add(r)
        for c in cc:
            recip = mail.Recipients.Add(c)
            recip.Type = 2  # olCC
        for att in attachments:
            mail.Attachments.Add(att)
        mail.Display()  # Show to user (don't send)
        return "New email composed successfully in Outlook."

    def reply_to_email(self, content: str, cc: list[str], attachments: list[str]) -> str:
        # Implementation using Outlook COM API...
        pass

    def forward_email(self, recipients: list[str], cc: list[str], attachments: list[str]) -> str:
        # Implementation using Outlook COM API...
        pass

    def get_email_content(self) -> str:
        # Get currently viewed email content...
        pass

    def find_and_select_first_email_from(self, sender: str) -> str:
        # Search and select email...
        pass
```

### Step 3: Create Registered Tool Classes

Each tool class uses `@register_tool` and injects the platform service:

```python
@register_tool
class WinComposeNewEmailTool(BaseTool):
    """Compose a new email in Outlook."""
    name = "compose_new_email"  # Same name as MacOS version

    def __init__(self, mail_service=None, compose_email_agent=None, **kwargs):
        self._mail = mail_service or WindowsMailService()
        self._compose_agent = compose_email_agent

    async def _arun(self, recipients: list[str], cc: list[str], subject: str,
                    context: str = "", attachments: list[str] | None = None) -> str:
        # Email formatting + compose logic
        body = context
        if self._compose_agent:
            from src.tiny_agent.models import ComposeEmailMode
            body = await self._compose_agent(
                context=context, email_thread="", mode=ComposeEmailMode.NEW
            )
        return self._mail.compose_email(
            recipients=recipients, cc=cc, subject=subject,
            content=body, attachments=attachments or [],
        )
```

### Step 4: Create a Platform Computer Class

```python
# src/tools/windows/computer.py
class WindowsComputer:
    def __init__(self):
        self.calendar = WindowsCalendarService()
        self.contacts = WindowsContactsService()
        self.mail = WindowsMailService()
        self.maps = WindowsMapsService()
        self.notes = WindowsNotesService()
        self.reminders = WindowsRemindersService()
        self.sms = WindowsSMSService()
        self.spotlight_search = WindowsSpotlightService()
        self.zoom = None
```

### Step 5: Load Tools at Startup

In your application entry point:

```python
import platform
from src.tools.registry import ToolRegistry

if platform.system() == "Darwin":
    ToolRegistry.discover_and_load("src/tools/macos", "src.tools.macos")
elif platform.system() == "Windows":
    ToolRegistry.discover_and_load("src/tools/windows", "src.tools.windows")
```

---

## Adding a New Tool

### Step 1: Create the Tool Class

Create a new file in the appropriate platform directory (e.g., `src/tools/macos/weather.py`):

```python
from typing import ClassVar
import aiohttp

from src.tools.base import BaseTool
from src.tools.registry import register_tool


@register_tool
class GetWeatherTool(BaseTool):
    """Get the current weather for a location.
    Returns temperature, conditions, and forecast."""

    # name auto-generated as "get_weather" from class name
    # description auto-generated from docstring above
    # parameters_schema auto-generated from _arun signature

    async def _arun(self, location: str, units: str = "metric") -> str:
        """
        Args:
            location: City name or coordinates.
            units: "metric" or "imperial".
        """
        # Implementation
        async with aiohttp.ClientSession() as session:
            url = f"https://api.weather.com/v1?loc={location}&units={units}"
            resp = await session.get(url, headers={"Authorization": f"Bearer {API_KEY}"})
            data = await resp.json()
            return f"Weather in {location}: {data['temp']}°{data['unit']}, {data['conditions']}"
```

### Step 2: That's It!

The `@register_tool` decorator automatically:
1. Registers the tool in the global registry under name `"get_weather"`
2. Generates the JSON Schema from the `_arun` method signature
3. Extracts the description from the docstring

The tool will appear in `ToolRegistry.get_tools_prompt()` and be available to the LLM.

### Step 3: (Optional) Add to App Enable System

If your tool belongs to a category that can be enabled/disabled:

1. Add a new `App` enum value in `src/tiny_agent/models.py`:
   ```python
   class App(Enum):
       ...
       WEATHER = "weather"
   ```

2. Add an enable flag in `src/config/settings.py`:
   ```python
   weather_enabled: bool = True
   ```

3. Map the app to tool names in `src/tiny_agent/tiny_agent_tools.py`:
   ```python
   APPS_TO_TOOL_NAMES[App.WEATHER] = {TinyAgentToolName.GET_WEATHER}
   ```

---

## Adding a New LLM Provider

### Step 1: Create the Client Class

Create `src/llm/anthropic_client.py`:

```python
from src.llm.base import BaseLLMClient


class AnthropicClient(BaseLLMClient):
    """LLM client for Anthropic's Claude API."""

    def __init__(self, api_key: str, model_name: str = "claude-3-opus-20240229"):
        self._api_key = api_key
        self._model_name = model_name

    def get_langchain_llm(self, streaming: bool = False, temperature: float = 0):
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=self._model_name,
            api_key=self._api_key,
            streaming=streaming,
            temperature=temperature,
        )

    def get_embedding_model(self):
        # Anthropic doesn't have embeddings; use OpenAI or HuggingFace
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(api_key=os.environ["OPENAI_API_KEY"])
```

### Step 2: Register in Factory

Update `src/llm/base.py`:

```python
@staticmethod
def from_settings(provider: str, **kwargs) -> "BaseLLMClient":
    if provider == "anthropic":
        from src.llm.anthropic_client import AnthropicClient
        return AnthropicClient(**kwargs)
    # ... existing providers
```

### Step 3: Add Settings

Add Anthropic-specific fields to `src/config/settings.py`:

```python
anthropic_api_key: str = ""
anthropic_model_name: str = "claude-3-opus-20240229"
```

---

## Testing

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_registry.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=term-missing
```

### Writing Tests for New Tools

```python
# tests/test_weather_tool.py
import pytest
from src.tools.registry import clear_registry

class TestGetWeatherTool:
    def setup_method(self):
        clear_registry()

    def teardown_method(self):
        clear_registry()

    @pytest.mark.asyncio
    async def test_returns_weather_data(self):
        from src.tools.macos.weather import GetWeatherTool
        tool = GetWeatherTool()
        result = await tool._arun(location="San Francisco")
        assert "San Francisco" in result
```

### Writing Tests for Service Implementations

```python
# tests/test_windows_mail.py
from unittest.mock import MagicMock
from src.tools.windows.mail import WindowsMailService

def test_compose_email():
    service = WindowsMailService()
    service.outlook = MagicMock()
    result = service.compose_email(
        recipients=["test@example.com"],
        subject="Test",
        content="Hello",
        attachments=[],
        cc=[],
    )
    assert "composed" in result.lower()
```

---

## Project Conventions

1. **Tool naming**: Use `snake_case` names. The `@register_tool` decorator auto-converts CamelCase class names (e.g., `GetWeatherTool` → `get_weather`).
2. **Service interfaces**: Use `Protocol` classes (structural subtyping), not ABC inheritance. This allows platform implementations to be independent.
3. **Dependency injection**: Tools should accept service instances via constructor, with platform defaults as fallback.
4. **Async first**: All tool `_arun` methods are async. Use `await` for I/O operations.
5. **Error handling**: Tools should return error messages as strings, not raise exceptions (the LLM can handle retry logic).
6. **No platform checks in tools**: Platform-specific logic belongs in service implementations, not in the tool class itself.
7. **Backward compatibility**: The shim layer (`tiny_agent.py`, `tiny_agent_tools.py`, `config.py`, `model_utils.py`) preserves all existing import paths.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
