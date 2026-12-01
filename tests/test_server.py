"""Tests for the MCP server registration."""

from canvas_mcp.server import TOOLS, app


def test_every_tool_is_registered_with_its_function_name():
    """The tools are exposed under the names of their functions."""
    names = [tool.__name__ for tool in TOOLS]

    assert names == [
        "list_courses",
        "get_course",
        "list_modules",
        "create_module",
    ]


def test_the_application_is_a_fastapi_app():
    """The served object is the FastAPI application."""
    assert app.title == "FastAPI"
