"""Base interface and local helper for building Muninn tool providers."""

from abc import ABC, abstractmethod
from collections.abc import Callable

from pydantic import BaseModel, ValidationError

from muninn.spec.execution import ToolRequest, ToolResponse
from muninn.spec.models import DomainManifest, ToolDefinition


class ToolProvider(ABC):
    """Base class that every Muninn tool provider must implement."""

    @abstractmethod
    def get_manifest(self) -> DomainManifest:
        """Return the domain manifest listing all available tools."""

    @abstractmethod
    def execute(self, request: ToolRequest) -> ToolResponse:
        """Run the requested tool and return the result."""

    @abstractmethod
    def is_available(self) -> bool:
        """Check whether this provider is ready to handle requests."""


class LocalDomainProvider(ToolProvider):
    """Helper for building a local Python tool provider for a single domain."""

    def __init__(self, domain: str, description: str, rules: str | None = None) -> None:
        """Set up a local provider for the given domain name and description."""
        self._name = domain
        self._rules = rules
        self._description = description
        self._tools: dict[str, ToolDefinition] = {}
        self._schemas: dict[str, type[BaseModel]] = {}
        self._handler: dict[str, Callable[..., ToolResponse]] = {}

    def register(
        self,
        name: str,
        description: str,
        arg_schema: type[BaseModel],
        handler: Callable[..., ToolResponse],
    ):
        """Add a tool along with its Pydantic argument model and handler function."""
        self._tools[name] = ToolDefinition(
            name=name,
            description=description,
            arg_schema=arg_schema.model_json_schema(),
        )
        self._handler[name] = handler
        self._schemas[name] = arg_schema

    def get_manifest(self) -> DomainManifest:
        """Build a DomainManifest from the tools registered on this provider."""
        return DomainManifest(
            name=self._name,
            rules=self._rules,
            description=self._description,
            tools=list(self._tools.values()),
        )

    def execute(self, request: ToolRequest) -> ToolResponse:
        """Validate the request arguments and run the matching tool handler.

        Returns an error ToolResponse if the tool isn't registered, the
        arguments fail validation, or the handler raises an exception.
        """
        if request.tool_name not in self._schemas:
            return ToolResponse(
                success=False, error=f"Unknown tool: {request.tool_name}"
            )
        try:
            validated = self._schemas[request.tool_name].model_validate(request.args)
            tool = self._handler[request.tool_name]
            output = tool(validated)
            return output
        except ValidationError as e:
            return ToolResponse(success=False, error=str(e))
        except Exception as e:
            return ToolResponse(success=False, error=f"{type(e).__name__}: {e}")

    def is_available(self) -> bool:
        """Always return True since local providers run directly in Python."""
        return True
