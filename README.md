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
Create a Pydantic model for your tool's arguments (use `Field(description=...)` so the router sees argument hints) and a handler function that returns a plain string.

```python
from pydantic import BaseModel, Field


class GetWeatherArgs(BaseModel):
    """Input schema for fetching current weather."""

    city: str | None = Field(
        default=None,
        description="Target city name. Leave null for the user's default location.",
    )


def handle_get_weather(args: GetWeatherArgs) -> str:
    """Executes the weather lookup and returns a text observation."""
    target = args.city or "Imus"
    return f"Current weather in {target}: 29°C, partly cloudy."
```

### 2. Create the Domain Provider & Register Tools
Instantiate `LocalDomainProvider` once for the domain, then register each tool belonging to that domain.

```python
from muninn.spec import LocalDomainProvider


def build_weather_provider() -> LocalDomainProvider:
    """Builds and returns the WEATHER domain provider."""
    provider = LocalDomainProvider(
        domain="WEATHER",
        description="Current weather, temperature, rain, and forecasts for a location.",
    )
    provider.register(
        name="get_weather",
        description="Get current temperature and weather conditions for a city.",
        args_model=GetWeatherArgs,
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
  from muninn.spec import DomainManifest, ExecuteRequest, ExecuteResponse

  app = FastAPI()
  provider = build_weather_provider()


  @app.get("/health")
  def health() -> dict[str, str]:
      return {"status": "ok"}


  @app.get("/manifest", response_model=DomainManifest)
  def get_manifest() -> DomainManifest:
      return provider.get_manifest()


  @app.post("/execute", response_model=ExecuteResponse)
  def execute(req: ExecuteRequest) -> ExecuteResponse:
      return ExecuteResponse(result=provider.execute(req.tool_name, req.args))
  ```

## Contract Reference

| Export | Type | Purpose |
| :--- | :--- | :--- |
| `ToolDefinition` | `BaseModel` | Declares a tool's `name`, `description`, and JSON Schema `args_schema`. |
| `DomainManifest` | `BaseModel` | Declares a `domain`, routing `description`, and list of `ToolDefinition` items. |
| `ExecuteRequest` | `BaseModel` | Standardized invocation payload (`tool_name`, `args`). |
| `ExecuteResponse` | `BaseModel` | Standardized string observation returned after execution (`result`). |
| `ToolProvider` | `Protocol` | Interface requiring `get_manifest()`, `execute()`, and `is_available()`. |
| `LocalDomainProvider` | `Class` | Adapter wrapping typed Python handlers and Pydantic schemas into a `ToolProvider`. |
