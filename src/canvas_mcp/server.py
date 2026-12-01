"""MCP server that exposes the Canvas tools over streamable HTTP."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from mcp.server.mcpserver import MCPServer

from canvas_mcp.tools.courses import get_course, list_courses
from canvas_mcp.tools.modules import create_module, list_modules

SERVER_NAME = "canvas"
TOOLS = [list_courses, get_course, list_modules, create_module]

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
app.mount("/", mcp_asgi_app)
