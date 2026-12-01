"""Vercel entry point: exposes the Canvas MCP application.

Vercel rewrites every request to this function and passes the original path in
the ``__vercel_path`` query parameter. The middleware in ``canvas_mcp.vercel``
restores that path before FastAPI routes the request.
"""

import importlib
import sys
from pathlib import Path


def load_application():
    """Load the MCP application from the src folder and add path restoring.

    Returns
    -------
    FastAPI
        Application served by Vercel.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    application = importlib.import_module("canvas_mcp.server").app
    vercel = importlib.import_module("canvas_mcp.vercel")
    application.add_middleware(vercel.RestoreOriginalPathMiddleware)
    return application


app = load_application()
