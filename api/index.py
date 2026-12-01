"""Vercel entry point: exposes the Canvas MCP application."""

import importlib
import sys
from pathlib import Path


def load_application():
    """Load the MCP application from the src folder.

    Returns
    -------
    FastAPI
        Application served by Vercel.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    return importlib.import_module("canvas_mcp.server").app


app = load_application()
