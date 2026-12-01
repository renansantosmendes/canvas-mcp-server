"""Chat in the terminal with a deep agent that uses the Canvas MCP server.

The agent connects to the MCP server over streamable HTTP, sends the Canvas
instance and key as headers, and loads the server's tools. Settings are read
from the environment or from a ``.env`` file, and secrets are never printed.

Run it from the repository root:

    python scripts/chat_canvas_agent.py

Type ``exit`` to leave the chat.
"""

import asyncio
import importlib
import os
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv

DEFAULT_MCP_URL = "https://canvas-mcp-server-sand.vercel.app/mcp"
MODEL_NAME = "gpt-4o-mini"
CHAT_MODULES = (
    "deepagents",
    "langchain_mcp_adapters.client",
    "langchain_openai",
)
EXIT_COMMANDS = {"exit", "quit", "sair"}
SYSTEM_PROMPT = (
    "You are an assistant for a teacher who uses Canvas LMS. Use the Canvas "
    "tools to read courses, students, assignments, modules and quizzes. "
    "Before "
    "creating a quiz or a module, confirm with the teacher the course, the "
    "content and whether it should be published. List tools return one page at "
    "a time, with a total. When you count items, use the total, and read more "
    "pages with offset while has_more is true. Answer in the language the "
    "teacher writes in."
)


@dataclass(frozen=True)
class ChatConfig:
    """Settings the chat needs, read from the environment.

    Parameters
    ----------
    mcp_url : str
        URL of the Canvas MCP server, ending in ``/mcp``.
    canvas_base_url : str
        Base URL of the Canvas instance.
    canvas_api_key : str
        Canvas API key. It is sent to the MCP server and never printed.
    openai_api_key : str
        OpenAI key used by the model. It is never printed.
    """

    mcp_url: str
    canvas_base_url: str
    canvas_api_key: str
    openai_api_key: str


def load_config(environ: Mapping[str, str] | None = None) -> ChatConfig:
    """Read the chat settings from the environment.

    Parameters
    ----------
    environ : Mapping[str, str] | None
        Variables to read. None uses ``os.environ``.

    Returns
    -------
    ChatConfig
        Settings ready to build the agent.

    Raises
    ------
    ValueError
        When a required variable is missing. The message names the variable,
        never its value.

    Example
    -------
    >>> env = {"CANVAS_BASE_URL": "https://x", "CANVAS_API_KEY": "k"}
    >>> env["OPENAI_API_KEY"] = "o"
    >>> load_config(env).mcp_url
    'https://canvas-mcp-server-sand.vercel.app/mcp'
    """
    variables = os.environ if environ is None else environ
    required = ("CANVAS_BASE_URL", "CANVAS_API_KEY", "OPENAI_API_KEY")
    missing = [
        name for name in required if not variables.get(name, "").strip()
    ]
    if missing:
        names = ", ".join(missing)
        raise ValueError(f"Missing environment variables: {names}.")
    return ChatConfig(
        mcp_url=variables.get("CANVAS_MCP_URL", DEFAULT_MCP_URL).strip(),
        canvas_base_url=variables["CANVAS_BASE_URL"].strip(),
        canvas_api_key=variables["CANVAS_API_KEY"].strip(),
        openai_api_key=variables["OPENAI_API_KEY"].strip(),
    )


def build_headers(config: ChatConfig) -> dict[str, str]:
    """Build the headers that tell the MCP server which Canvas to use.

    Parameters
    ----------
    config : ChatConfig
        Settings with the Canvas instance and key.

    Returns
    -------
    dict[str, str]
        ``X-Canvas-Base-URL`` and ``X-Canvas-API-Key`` headers.
    """
    return {
        "X-Canvas-Base-URL": config.canvas_base_url,
        "X-Canvas-API-Key": config.canvas_api_key,
    }


async def build_agent(config: ChatConfig) -> Any:
    """Connect to the MCP server and create a deep agent with its tools.

    Parameters
    ----------
    config : ChatConfig
        Settings for the connection and the model.

    Returns
    -------
    Any
        Compiled deep agent that accepts ``{"messages": [...]}``.
    """
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langchain_openai import ChatOpenAI
    from deepagents import create_deep_agent

    client = MultiServerMCPClient(
        {
            "canvas": {
                "transport": "streamable_http",
                "url": config.mcp_url,
                "headers": build_headers(config),
            }
        }
    )
    tools = await client.get_tools()
    model = ChatOpenAI(
        model=MODEL_NAME,
        api_key=config.openai_api_key,
        temperature=0,
    )
    return create_deep_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )


def missing_chat_dependency() -> str | None:
    """Check that the packages the chat needs can be imported.

    Returns
    -------
    str | None
        None when every package imports. Otherwise, a message that names the
        failing import and says which environment to use.

    Example
    -------
    >>> isinstance(missing_chat_dependency(), (str, type(None)))
    True
    """
    try:
        for module_name in CHAT_MODULES:
            importlib.import_module(module_name)
    except ImportError as error:
        return (
            f"{error}. Run the chat with the chat environment, "
            "for example .venv-chat\Scripts\python scripts\chat_canvas_agent.py."
        )
    return None


def last_answer(messages: list[Any]) -> str:
    """Return the text of the last message of a conversation.

    Parameters
    ----------
    messages : list[Any]
        Messages returned by the agent.

    Returns
    -------
    str
        Text of the last message, or an empty string when there is none.
    """
    if not messages:
        return ""
    return str(messages[-1].content)


async def chat_loop(agent: Any) -> None:
    """Read questions from the terminal and print the agent's answers.

    The whole conversation is sent on every turn, so the agent remembers what
    was said earlier in the session.

    Parameters
    ----------
    agent : Any
        Deep agent built by ``build_agent``.
    """
    from langchain_core.messages import HumanMessage

    history: list[Any] = []
    print("Connected to the Canvas MCP server. Type 'exit' to leave.")
    while True:
        question = (await asyncio.to_thread(input, "you> ")).strip()
        if not question:
            continue
        if question.lower() in EXIT_COMMANDS:
            break
        history.append(HumanMessage(content=question))
        result = await agent.ainvoke({"messages": history})
        history = list(result["messages"])
        print(f"agent> {last_answer(history)}\n")


async def main() -> int:
    """Load the settings, connect to the MCP server and start the chat.

    Returns
    -------
    int
        Process exit code: 0 on a normal exit, 1 on a configuration or
        connection error.
    """
    load_dotenv()
    try:
        config = load_config()
    except ValueError as error:
        print(f"Configuration error: {error}")
        return 1
    problem = missing_chat_dependency()
    if problem is not None:
        print(f"Chat dependencies are not usable: {problem}")
        return 1
    try:
        agent = await build_agent(config)
    except Exception as error:
        print(
            f"Could not connect to the MCP server at {config.mcp_url}: "
            f"{type(error).__name__}: {error}"
        )
        return 1
    await chat_loop(agent)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(asyncio.run(main()))
