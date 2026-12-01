from canvas_mcp.server import TOOLS, app


def test_every_tool_is_registered_with_its_function_name():
    assert [tool.__name__ for tool in TOOLS] == ["list_courses", "get_course", "list_modules", "create_module"]


def test_the_application_is_a_fastapi_app():
    assert app.title == "FastAPI"
