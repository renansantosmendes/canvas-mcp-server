"""Tests that the documentation lists every registered tool."""

from pathlib import Path

from canvas_mcp.server import TOOLS

ROOT = Path(__file__).resolve().parent.parent


def test_tools_reference_lists_every_registered_tool():
    """Each registered tool appears in docs/tools.md."""
    reference = (ROOT / "docs" / "tools.md").read_text(encoding="utf-8")

    missing = [
        tool.__name__
        for tool in TOOLS
        if f"`{tool.__name__}`" not in reference
    ]

    assert missing == []


def test_readme_links_to_the_tools_reference():
    """The README points readers to the tools reference."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert "docs/tools.md" in readme
    assert f"{len(TOOLS)} tools" in readme
