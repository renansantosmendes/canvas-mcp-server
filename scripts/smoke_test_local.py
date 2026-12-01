"""Run the Canvas MCP server locally over stdio and check its tools.

The script starts ``scripts/run_stdio_server.py`` as a child process, talks to
it with the official MCP client, and runs a set of checks against the real
Canvas instance configured in ``.env``. It prints one PASS or FAIL line per
check and never prints the Canvas key.

Run it from the repository root:

    .venv/Scripts/python scripts/smoke_test_local.py            # Windows
    .venv/bin/python scripts/smoke_test_local.py                # macOS and Linux
    .venv/Scripts/python scripts/smoke_test_local.py --course-id 271855

Exit code 0 means every check passed, 1 means at least one failed.
"""

import argparse
import asyncio
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

REPO_ROOT = Path(__file__).resolve().parent.parent
LAUNCHER = REPO_ROOT / "scripts" / "run_stdio_server.py"
EXPECTED_TOOL_COUNT = 42
EXPECTED_TOOLS = {
    "list_courses",
    "get_course",
    "list_modules",
    "create_module",
    "create_quiz",
}
PAGE_SIZE = 5


@dataclass(frozen=True)
class CheckResult:
    """Outcome of one check.

    Parameters
    ----------
    name : str
        Short description of what was checked.
    passed : bool
        Whether the check passed.
    detail : str
        Extra information shown next to the result. Never contains secrets.
    """

    name: str
    passed: bool
    detail: str


def payload_of(result: Any) -> Any:
    """Return the data of a tool result, whatever shape the server used.

    Parameters
    ----------
    result : Any
        Result returned by ``ClientSession.call_tool``.

    Returns
    -------
    Any
        Structured content when present, otherwise the parsed text content.
    """
    structured = getattr(result, "structuredContent", None)
    if isinstance(structured, dict):
        if set(structured) == {"result"}:
            return structured["result"]
        return structured
    text = result.content[0].text if result.content else ""
    return json.loads(text) if text else None


def check_tools_listed(names: list[str]) -> CheckResult:
    """Check that the server exposes every expected tool.

    Parameters
    ----------
    names : list[str]
        Names of the tools the server listed.

    Returns
    -------
    CheckResult
        Passed when the count matches and every expected tool is present.
    """
    missing = sorted(EXPECTED_TOOLS - set(names))
    passed = len(names) == EXPECTED_TOOL_COUNT and not missing
    detail = f"{len(names)} tools" + (f", missing {missing}" if missing else "")
    return CheckResult("tools/list exposes the expected tools", passed, detail)


def check_courses_page(payload: Any) -> CheckResult:
    """Check the first page of list_courses.

    Parameters
    ----------
    payload : Any
        Data returned by list_courses.

    Returns
    -------
    CheckResult
        Passed when the page has a total, consistent counts and course items.
    """
    if not isinstance(payload, dict) or "items" not in payload:
        return CheckResult("list_courses returns a page", False, "no items key")
    items = payload["items"]
    consistent = payload.get("returned") == len(items) and payload.get("total", 0) >= len(items)
    has_fields = all("id" in item and "name" in item for item in items)
    passed = consistent and has_fields and payload.get("total", 0) > 0
    detail = f"total {payload.get('total')}, returned {payload.get('returned')}"
    return CheckResult("list_courses returns a consistent page", passed, detail)


def check_course_detail(payload: Any, course_id: int) -> CheckResult:
    """Check that get_course returns the course that was asked for.

    Parameters
    ----------
    payload : Any
        Data returned by get_course.
    course_id : int
        Id of the course that was requested.

    Returns
    -------
    CheckResult
        Passed when the returned id matches and a name is present.
    """
    passed = isinstance(payload, dict) and payload.get("id") == course_id and bool(payload.get("name"))
    return CheckResult("get_course returns the requested course", passed, f"course {course_id}")


def check_modules_page(payload: Any) -> CheckResult:
    """Check that list_modules returns a page with a total.

    Parameters
    ----------
    payload : Any
        Data returned by list_modules.

    Returns
    -------
    CheckResult
        Passed when the payload is a page with items no longer than the limit.
    """
    passed = (
        isinstance(payload, dict)
        and isinstance(payload.get("items"), list)
        and payload.get("returned", -1) <= PAGE_SIZE
    )
    detail = f"total {payload.get('total') if isinstance(payload, dict) else '?'}"
    return CheckResult("list_modules returns a page", passed, detail)


def check_error_result(payload: Any, label: str) -> CheckResult:
    """Check that a call that must fail returns an error, not data.

    Parameters
    ----------
    payload : Any
        Data returned by the tool.
    label : str
        Description of the call, used in the report.

    Returns
    -------
    CheckResult
        Passed when the payload contains an ``error`` key.
    """
    passed = isinstance(payload, dict) and "error" in payload
    return CheckResult(label, passed, "error returned as expected" if passed else "no error")


def check_paging(first: Any, second: Any) -> CheckResult:
    """Check that two consecutive pages do not repeat items.

    Parameters
    ----------
    first : Any
        First page returned by list_courses.
    second : Any
        Second page, requested with a larger offset.

    Returns
    -------
    CheckResult
        Passed when the two pages share no item id, or when the list is too
        short to have a second page.
    """
    if not isinstance(first, dict) or not isinstance(second, dict):
        return CheckResult("paging returns distinct pages", False, "invalid pages")
    if first.get("total", 0) <= PAGE_SIZE:
        return CheckResult("paging returns distinct pages", True, "list fits in one page")
    first_ids = {item["id"] for item in first["items"]}
    second_ids = {item["id"] for item in second["items"]}
    passed = bool(second_ids) and first_ids.isdisjoint(second_ids)
    return CheckResult("paging returns distinct pages", passed, f"{len(second_ids)} items on page 2")


async def run_checks(course_id: int | None) -> list[CheckResult]:
    """Start the local server and run every check against it.

    Parameters
    ----------
    course_id : int | None
        Course to check in detail. None uses the first course of the account.

    Returns
    -------
    list[CheckResult]
        One result per check, in the order they ran.
    """
    parameters = StdioServerParameters(
        command=sys.executable,
        args=[str(LAUNCHER)],
        cwd=str(REPO_ROOT),
    )
    results: list[CheckResult] = []
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            listed = await session.list_tools()
            results.append(check_tools_listed([tool.name for tool in listed.tools]))

            courses = payload_of(await session.call_tool("list_courses", {}))
            results.append(check_courses_page(courses))
            chosen = course_id
            if chosen is None and isinstance(courses, dict) and courses.get("items"):
                chosen = courses["items"][0]["id"]
            if chosen is None:
                results.append(CheckResult("a course is available to check", False, "no course found"))
                return results

            detail = payload_of(await session.call_tool("get_course", {"course_id": chosen}))
            results.append(check_course_detail(detail, chosen))

            modules = payload_of(
                await session.call_tool("list_modules", {"course_id": chosen, "limit": PAGE_SIZE})
            )
            results.append(check_modules_page(modules))

            bad_limit = payload_of(await session.call_tool("list_courses", {"limit": 0}))
            results.append(check_error_result(bad_limit, "invalid limit returns an error"))

            second = payload_of(
                await session.call_tool("list_courses", {"limit": PAGE_SIZE, "offset": PAGE_SIZE})
            )
            first = payload_of(
                await session.call_tool("list_courses", {"limit": PAGE_SIZE, "offset": 0})
            )
            results.append(check_paging(first, second))
    return results


def print_report(results: list[CheckResult]) -> None:
    """Print one line per check and a summary.

    Parameters
    ----------
    results : list[CheckResult]
        Outcomes to print.
    """
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        print(f"[{status}] {result.name} ({result.detail})")
    passed = sum(1 for result in results if result.passed)
    print(f"\n{passed}/{len(results)} checks passed.")


def main(arguments: list[str] | None = None) -> int:
    """Parse the options, run the checks and report the result.

    Parameters
    ----------
    arguments : list[str] | None
        Command line arguments. None reads ``sys.argv``.

    Returns
    -------
    int
        0 when every check passed, 1 otherwise.
    """
    parser = argparse.ArgumentParser(description="Smoke-test the local Canvas MCP server.")
    parser.add_argument("--course-id", type=int, default=None, help="course to check in detail")
    options = parser.parse_args(arguments)
    results = asyncio.run(run_checks(options.course_id))
    print_report(results)
    return 0 if all(result.passed for result in results) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
