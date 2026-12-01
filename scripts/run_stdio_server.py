"""Start the Canvas MCP server over stdio, for local MCP clients.

Local clients run this file with the repository as the working directory:

    .venv/Scripts/python scripts/run_stdio_server.py    # Windows
    .venv/bin/python scripts/run_stdio_server.py        # macOS and Linux

It adds ``src/`` to the import path, so no installation is needed.
"""

import importlib
import sys
from pathlib import Path

SOURCE_DIRECTORY = Path(__file__).resolve().parent.parent / "src"
if str(SOURCE_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIRECTORY))



def run() -> int:
    """Import the entry point after the path is set, and run it.

    Returns
    -------
    int
        Process exit code.
    """
    entry = importlib.import_module("canvas_mcp.__main__")
    return entry.main()


if __name__ == "__main__":
    sys.exit(run())
