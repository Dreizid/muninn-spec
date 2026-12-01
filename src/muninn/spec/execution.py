"""Models for running tools and returning their results."""

from typing import Any

from pydantic import BaseModel


class ToolRequest(BaseModel):
    """Input passed when calling a tool."""

    tool_name: str
    args: dict[str, Any] = {}


class ToolResponse(BaseModel):
    """Result returned after a tool runs."""

    result: Any = None
    context_prompt: str | None = None
    success: bool
    error: str | None = None
