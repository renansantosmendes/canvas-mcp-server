"""Run the Canvas MCP server over stdio, for local MCP clients.

Start it with ``python -m canvas_mcp`` from the repository root. The client
starts the process and talks to it through standard input and output. Canvas
settings come from the environment or from the ``.env`` file.
"""

import sys

from dotenv import load_dotenv

from canvas_mcp.server import mcp

STDIO_TRANSPORT = "stdio"


def main() -> int:
    """Load the environment and serve the MCP tools over stdio.

    Returns
    -------
    int
        Process exit code, 0 when the client closes the connection.
    """
    load_dotenv()
    mcp.run(transport=STDIO_TRANSPORT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
