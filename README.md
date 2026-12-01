# muninn-spec

Shared contracts, wire models, and provider SDK for the **Muninn** ecosystem (`muninn.spec`).

`muninn-spec` defines the boundary between the Edge router (`muninn-edge`) and tool providers—whether built-in local tools or external HTTP plugins.

## Installation

### Local Development (Editable)
```bash
uv add --editable ../muninn-spec
```

### From Git
```bash
uv add "muninn-spec @ git+https://github.com/Dreizid/muninn-spec.git"
```

## Step-by-Step: Implementing a Domain Provider

### 1. Define Your Input Schema and Handler
Create a Pydantic model for your tool's arguments (use `Field(description=...)` so the router sees argument hints) and a handler function that returns a `ToolResponse`.

```python
from pydantic import BaseModel, Field
from muninn.spec.execution import ToolResponse


class GetWeatherArgs(BaseModel):
    """Input schema for fetching current weather."""

    city: str | None = Field(
        default=None,
        description="Target city name. Leave null for the user's default location.",
    )


def handle_get_weather(args: GetWeatherArgs) -> ToolResponse:
    """Look up the weather and return a ToolResponse."""
    target = args.city or "Imus"
    return ToolResponse(
        result=f"Current weather in {target}: 29°C, partly cloudy.",
        success=True,
    )
```

### 2. Create the Domain Provider & Register Tools
Instantiate `LocalDomainProvider` once for the domain, then register each tool belonging to that domain.

```python
from muninn.spec.provider import LocalDomainProvider


def build_weather_provider() -> LocalDomainProvider:
    """Builds and returns the WEATHER domain provider."""
    provider = LocalDomainProvider(
        domain="WEATHER",
        description="Current weather, temperature, rain, and forecasts for a location.",
    )
    provider.register(
        name="get_weather",
        description="Get current temperature and weather conditions for a city.",
        arg_schema=GetWeatherArgs,
        handler=handle_get_weather,
    )
    return provider
```

### 3. Register the Provider with Edge (or Expose Over HTTP)

* **Option A — Built-in Local Tool (`muninn-edge`):**
  Instantiate your provider in `main.py` and pass it into the Edge provider list:
  ```python
  providers = [
      build_weather_provider(),
  ]
  ```

* **Option B — External HTTP Plugin (Separate Process / Repo):**
  Wrap your provider in a thin HTTP server exposing `/health`, `/manifest`, and `/execute`, then add its URL to your Edge configuration:
  ```python
  from fastapi import FastAPI
  from muninn.spec.execution import ToolRequest, ToolResponse
  from muninn.spec.models import DomainManifest

  app = FastAPI()
  provider = build_weather_provider()


  @app.get("/health")
  def health() -> dict[str, str]:
      return {"status": "ok"}


  @app.get("/manifest", response_model=DomainManifest)
  def get_manifest() -> DomainManifest:
      return provider.get_manifest()


  @app.post("/execute", response_model=ToolResponse)
  def execute(req: ToolRequest) -> ToolResponse:
      return provider.execute(req)
  ```

## Contract Reference

| Export | Type | Purpose |
| :--- | :--- | :--- |
| `ToolDefinition` | `BaseModel` | Describes a tool's `name`, `description`, and JSON Schema `arg_schema`. |
| `DomainManifest` | `BaseModel` | Describes a domain's `name`, `description`, optional `rules`, and list of `ToolDefinition` items. |
| `ToolRequest` | `BaseModel` | Input sent to run a tool (`tool_name`, `args`). |
| `ToolResponse` | `BaseModel` | Result returned by a tool (`result`, `context_prompt`, `success`, `error`). |
| `ToolProvider` | `ABC` | Base class requiring `get_manifest()`, `execute()`, and `is_available()`. |
| `LocalDomainProvider` | `Class` | Helper that wraps Python handler functions and Pydantic schemas into a `ToolProvider`. |
