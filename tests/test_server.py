"""Tests for the MCP server registration."""

from canvas_mcp.server import TOOLS, app

EXPECTED_TOOL_NAMES = {
    "list_courses", "get_course",
    "get_my_account", "get_my_profile", "list_my_courses",
    "list_my_favorite_courses", "list_my_todo_items",
    "list_my_upcoming_events", "list_my_missing_submissions",
    "list_my_activity_stream", "list_my_files",
    "list_course_users", "list_enrollments", "list_sections", "list_groups",
    "list_assignments", "list_assignment_groups",
    "list_modules", "create_module",
    "list_pages", "list_course_files", "list_discussion_topics",
    "list_quizzes", "list_rubrics", "list_outcome_groups",
    "get_outcome_results", "list_custom_gradebook_columns", "get_late_policy",
    "list_course_tabs", "get_course_settings", "list_course_features",
    "list_external_tools", "list_content_migrations", "list_collaborations",
    "get_course_activity", "get_assignment_analytics",
    "list_conversations", "list_calendar_events", "list_planner_items",
    "list_terms", "list_account_outcome_groups",
    "create_quiz",
}


def test_every_tool_is_registered_once_with_its_function_name():
    """Each tool is exposed under its function name, with no duplicates."""
    names = [tool.__name__ for tool in TOOLS]

    assert len(names) == len(set(names))
    assert set(names) == EXPECTED_TOOL_NAMES


def test_the_application_is_a_fastapi_app():
    """The served object is the FastAPI application."""
    assert app.title == "FastAPI"
