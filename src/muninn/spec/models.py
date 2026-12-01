"""Models for describing domains and the tools they provide."""

from typing import Any

from pydantic import BaseModel, field_validator


class ToolDefinition(BaseModel):
    """Describes a single tool, including its name, purpose, and expected arguments."""

    name: str
    description: str
    arg_schema: dict[str, Any]

    @field_validator("name")
    @classmethod
    def normalize_tool_name(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not cleaned:
            raise ValueError("Tool name cannot be empty.")
        return cleaned


class DomainManifest(BaseModel):
    """Describes a tool domain, its optional rules, and all tools it exposes."""

    name: str
    description: str
    rules: str | None = None
    tools: list[ToolDefinition]

    @field_validator("name")
    @classmethod
    def normalize_domain_name(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not cleaned:
            raise ValueError("Domain name cannot be empty.")
        return cleaned
