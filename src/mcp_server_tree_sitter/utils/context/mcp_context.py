"""Context handling for MCP operations with progress reporting."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


class ProgressScope:
    """Scope for tracking progress of an operation."""

    def __init__(self, context: "MCPContext", total: int, description: str) -> None:
        """Initialize a progress scope.

        Args:
            context: The parent MCPContext
            total: Total number of steps
            description: Description of the operation
        """
        self.context = context
        self.total = total
        self.description = description
        self.current = 0

    async def update(self, step: int = 1) -> None:
        """Update progress by a number of steps.

        Args:
            step: Number of steps to add to progress
        """
        self.current += step
        self.current = min(self.current, self.total)
        await self.context.report_progress(self.current, self.total)

    async def set_progress(self, current: int) -> None:
        """Set progress to a specific value.

        Args:
            current: Current progress value
        """
        self.current = max(0, min(current, self.total))
        await self.context.report_progress(self.current, self.total)


class MCPContext:
    """Context for MCP operations with progress reporting."""

    def __init__(self, ctx: Any | None = None) -> None:
        """Initialize context with optional MCP context.

        Args:
            ctx: MCP context object, if available
        """
        self.ctx = ctx
        self.total_steps = 0
        self.current_step = 0

    async def report_progress(self, current: int, total: int) -> None:
        """Report progress to the MCP client.

        Args:
            current: Current progress value
            total: Total steps
        """
        self.current_step = current
        self.total_steps = total

        if self.ctx and hasattr(self.ctx, "report_progress"):
            # The client method is a coroutine. Calling it without await drops the report.
            try:
                await self.ctx.report_progress(current, total)
            except Exception as e:
                logger.warning(f"Failed to report progress: {e}")
        # Log progress if no MCP context
        elif total > 0:
            percentage = int((current / total) * 100)
            logger.debug(f"Progress: {percentage}% ({current}/{total})")

    async def info(self, message: str) -> None:
        """Log an info message.

        Args:
            message: Message to log
        """
        logger.info(message)
        if self.ctx and hasattr(self.ctx, "info"):
            try:
                await self.ctx.info(message)
            except Exception as e:
                logger.warning(f"Failed to send info message: {e}")

    async def warning(self, message: str) -> None:
        """Log a warning message.

        Args:
            message: Message to log
        """
        logger.warning(message)
        if self.ctx and hasattr(self.ctx, "warning"):
            try:
                await self.ctx.warning(message)
            except Exception as e:
                logger.warning(f"Failed to send warning message: {e}")

    async def error(self, message: str) -> None:
        """Log an error message.

        Args:
            message: Message to log
        """
        logger.error(message)
        if self.ctx and hasattr(self.ctx, "error"):
            try:
                await self.ctx.error(message)
            except Exception as e:
                logger.warning(f"Failed to send error message: {e}")

    @asynccontextmanager
    async def progress_scope(self, total: int, description: str) -> AsyncGenerator[ProgressScope, None]:
        """Context manager for tracking progress of an operation.

        Args:
            total: Total number of steps
            description: Description of the operation

        Yields:
            ProgressScope object for updating progress
        """
        # Create the scope before the body so a failure cannot reference it unbound.
        scope = ProgressScope(self, total, description)
        await self.info(f"Starting: {description}")
        await scope.update(0)
        succeeded = False
        try:
            yield scope
            succeeded = True
        finally:
            # A failed body must not look complete.
            if succeeded and scope.current < scope.total:
                await scope.set_progress(scope.total)
            if succeeded:
                await self.info(f"Completed: {description}")

    def with_mcp_context(self, ctx: Any) -> "MCPContext":
        """Create a new context with the given MCP context.

        Args:
            ctx: MCP context object

        Returns:
            New MCPContext with the given MCP context
        """
        return MCPContext(ctx)

    @staticmethod
    def from_mcp_context(ctx: Any | None) -> "MCPContext":
        """Create a context from an MCP context.

        Args:
            ctx: MCP context object or None

        Returns:
            New MCPContext
        """
        return MCPContext(ctx)

    def try_get_mcp_context(self) -> Any | None:
        """Get the wrapped MCP context if available.

        Returns:
            MCP context or None
        """
        return self.ctx
