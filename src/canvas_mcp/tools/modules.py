"""Tools that read and create the modules of a Canvas course."""

import logging
from typing import Any

from canvas_mcp.tools.common import (
    paginated,
    fetch_list,
    post_form,
    report_failures,
    require_text,
)


LOGGER = logging.getLogger(__name__)


def summarize_module(module: dict[str, Any]) -> dict[str, Any]:
    """Keep the fields of a module that a model needs to read it.

    Parameters
    ----------
    module : dict[str, Any]
        Module object returned by the Canvas API.

    Returns
    -------
    dict[str, Any]
        Dictionary with ``id``, ``name``, ``position``, ``published`` and
        ``items_count``.

    Example
    -------
    >>> summarize_module({"id": 1, "name": "Week 1"})["name"]
    'Week 1'
    """
    return {
        "id": module.get("id"),
        "name": module.get("name"),
        "position": module.get("position"),
        "published": module.get("published"),
        "items_count": module.get("items_count"),
    }


@report_failures
@paginated
def list_modules(course_id: int) -> dict[str, Any]:
    """List the modules of a course, in the order students see them.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        One summary per module, or ``{"error": ...}`` when Canvas fails.
    """
    modules = fetch_list(f"/api/v1/courses/{course_id}/modules")
    return [summarize_module(module) for module in modules]


@report_failures
@paginated
def create_module(
    course_id: int,
    name: str,
    published: bool = False,
) -> dict[str, Any]:
    """Create a module in a course. This changes the course, so confirm first.

    A module created with published=True is visible to students right away.
    The default keeps it as a draft, so it can be reviewed in Canvas first.

    Parameters: course_id is the numeric Canvas id of the course; name is the
    title of the module; published decides whether students can see it now.

    Returns
    -------
    dict[str, Any]
        Summary of the created module, or ``{"error": ...}`` when it fails.
    """
    module_name = require_text(name, "name")
    module = post_form(
        f"/api/v1/courses/{course_id}/modules",
        {
            "module[name]": module_name,
            "module[published]": "true" if published else "false",
        },
    )
    LOGGER.info(
        "Created module %s in course %s (published=%s)",
        module.get("id"),
        course_id,
        published,
    )
    return summarize_module(module)


TOOLS = [list_modules, create_module]
