"""Models for describing domains and the tools they provide."""

from typing import Any

from pydantic import BaseModel


class ToolDefinition(BaseModel):
    """Describes a single tool, including its name, purpose, and expected arguments."""

    name: str
    description: str
    arg_schema: dict[str, Any]


class DomainManifest(BaseModel):
    """Describes a tool domain, its optional rules, and all tools it exposes."""

    name: str
    description: str
    rules: str | None = None
    tools: list[ToolDefinition]
