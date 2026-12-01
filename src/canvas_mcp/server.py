"""MCP server that exposes the Canvas tools over streamable HTTP."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from mcp.server.mcpserver import MCPServer

from canvas_mcp.logging_setup import configure_logging
from canvas_mcp.middleware import canvas_credentials_middleware
from canvas_mcp.tools import (
    accounts,
    analytics,
    assessment,
    assignments,
    communication,
    content,
    course_settings,
    courses,
    modules,
    people,
    quizzes,
    users,
)

configure_logging()

SERVER_NAME = "canvas"
TOOLS = [
    *courses.TOOLS,
    *users.TOOLS,
    *people.TOOLS,
    *assignments.TOOLS,
    *modules.TOOLS,
    *content.TOOLS,
    *assessment.TOOLS,
    *course_settings.TOOLS,
    *analytics.TOOLS,
    *communication.TOOLS,
    *accounts.TOOLS,
    *quizzes.TOOLS,
]

mcp = MCPServer(SERVER_NAME)
for tool_function in TOOLS:
    mcp.tool(name=tool_function.__name__)(tool_function)

mcp_asgi_app = mcp.streamable_http_app(host="0.0.0.0", stateless_http=True)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Start the MCP session manager with the FastAPI application.

    Parameters
    ----------
    app : FastAPI
        Application whose lifetime controls the session manager.

    Yields
    ------
    None
        Control returns to the application while it runs.
    """
    async with mcp.session_manager.run():
        yield


app = FastAPI(lifespan=lifespan)
app.middleware("http")(canvas_credentials_middleware)
app.mount("/", mcp_asgi_app)
