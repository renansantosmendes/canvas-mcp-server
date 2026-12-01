"""Tools that read the assessment setup: quizzes, rubrics and grades."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, fetch_object, report_failures


@report_failures
def list_quizzes(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the quizzes of a course, with their type and publication state.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas quiz objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/quizzes")


@report_failures
def list_rubrics(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the grading rubrics of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas rubric objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/rubrics")


@report_failures
def list_outcome_groups(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the learning outcome groups of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas outcome group objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/outcome_groups")


@report_failures
def get_outcome_results(course_id: int) -> dict[str, Any]:
    """Show the learning outcome results of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        Canvas outcome results, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_object(f"/api/v1/courses/{course_id}/outcome_results")


@report_failures
def list_custom_gradebook_columns(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the custom columns of the gradebook, such as attendance.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas custom column objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/custom_gradebook_columns")


@report_failures
def get_late_policy(course_id: int) -> dict[str, Any]:
    """Show the late submission policy of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        Canvas late policy object, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_object(f"/api/v1/courses/{course_id}/late_policy")


TOOLS = [
    list_quizzes,
    list_rubrics,
    list_outcome_groups,
    get_outcome_results,
    list_custom_gradebook_columns,
    get_late_policy,
]
