"""Tests for the local stdio entry point and for keeping logs off stdout."""

import logging

from canvas_mcp import __main__ as entry
from canvas_mcp.logging_setup import configure_logging


def test_main_serves_the_tools_over_stdio(monkeypatch):
    """The entry point runs the MCP server with the stdio transport."""
    calls = []

    def fake_run(transport):
        """Record the transport the entry point asks for.

        Parameters
        ----------
        transport : str
            Transport name.
        """
        calls.append(transport)

    monkeypatch.setattr(entry.mcp, "run", fake_run)

    code = entry.main()

    assert code == 0
    assert calls == ["stdio"]


def test_logs_are_written_to_standard_error_not_standard_output(capsys):
    """Stdout is reserved for the protocol, so logs must not use it."""
    configure_logging({"LOG_LEVEL": "INFO"})
    logger = logging.getLogger("canvas_mcp.test_stdio")
    logger.info("a log line")

    captured = capsys.readouterr()

    assert "a log line" not in captured.out
    assert "a log line" in captured.err
