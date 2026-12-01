"""Tests for the checks of the local smoke-test script."""

from types import SimpleNamespace

from scripts import smoke_test_local as smoke


def test_tools_check_needs_the_expected_count_and_names():
    """All expected tools must be present, and the count must match."""
    extra = [f"tool{index}" for index in range(41)]
    names = extra + sorted(smoke.EXPECTED_TOOLS)

    assert smoke.check_tools_listed(names).passed is False
    assert smoke.check_tools_listed(names[:-1]).passed is False


def test_courses_page_is_consistent():
    """A page whose counts match its items passes."""
    page = {"total": 2, "returned": 1, "items": [{"id": 1, "name": "AI"}]}

    assert smoke.check_courses_page(page).passed is True


def test_courses_page_with_wrong_count_fails():
    """A returned count that does not match the items fails."""
    page = {"total": 2, "returned": 5, "items": [{"id": 1, "name": "AI"}]}

    assert smoke.check_courses_page(page).passed is False


def test_course_detail_must_match_the_requested_id():
    """get_course must return the course that was asked for."""
    assert smoke.check_course_detail({"id": 7, "name": "X"}, 7).passed is True
    assert smoke.check_course_detail({"id": 8, "name": "X"}, 7).passed is False


def test_error_check_requires_an_error_key():
    """A call that must fail passes only when an error is returned."""
    assert smoke.check_error_result({"error": "bad"}, "label").passed is True
    assert smoke.check_error_result({"items": []}, "label").passed is False


def test_paging_detects_repeated_items():
    """Two pages that share an id fail the paging check."""
    first = {"total": 10, "items": [{"id": i} for i in range(5)]}
    repeated = {"total": 10, "items": [{"id": 4}, {"id": 5}]}
    distinct = {"total": 10, "items": [{"id": 5}, {"id": 6}]}

    assert smoke.check_paging(first, repeated).passed is False
    assert smoke.check_paging(first, distinct).passed is True


def test_payload_of_unwraps_list_results():
    """A list wrapped as {"result": ...} is unwrapped."""
    result = SimpleNamespace(structuredContent={"result": [1, 2]}, content=[])

    assert smoke.payload_of(result) == [1, 2]


def test_payload_of_falls_back_to_text_content():
    """Without structured content, the JSON text is parsed."""
    block = SimpleNamespace(text='{"a": 1}')
    result = SimpleNamespace(structuredContent=None, content=[block])

    assert smoke.payload_of(result) == {"a": 1}


def test_print_report_lists_failures_and_the_summary(capsys):
    """Failed checks are marked FAIL and the summary counts the passes."""
    failing = [smoke.CheckResult("x", False, "d")]
    passing = [smoke.CheckResult("x", True, "d")]

    smoke.print_report(failing)
    report = capsys.readouterr().out

    assert "[FAIL] x" in report
    assert "0/1 checks passed" in report
    assert smoke.print_report(passing) is None
