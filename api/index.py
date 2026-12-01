"""Vercel entry point: exposes the Canvas MCP application."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from canvas_mcp.server import app
