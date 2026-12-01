"""Tests for the terminal chat script; the agent itself is not started."""

import sys

import pytest

from scripts import chat_canvas_agent
from scripts.chat_canvas_agent import (
    DEFAULT_MCP_URL,
    ChatConfig,
    build_headers,
    last_answer,
    load_config,
)

FULL_ENVIRONMENT = {
    "CANVAS_BASE_URL": "https://pucminas.instructure.com",
    "CANVAS_API_KEY": "canvas-secret",
    "OPENAI_API_KEY": "openai-secret",
}


def test_load_config_uses_the_default_mcp_url():
    """Without CANVAS_MCP_URL the production server is used."""
    config = load_config(FULL_ENVIRONMENT)

    assert config.mcp_url == DEFAULT_MCP_URL
    assert config.canvas_api_key == "canvas-secret"


def test_load_config_accepts_another_mcp_url():
    """CANVAS_MCP_URL points the chat to another deployment."""
    environment = {
        **FULL_ENVIRONMENT,
        "CANVAS_MCP_URL": "http://localhost:8000/mcp",
    }
    config = load_config(environment)

    assert config.mcp_url == "http://localhost:8000/mcp"


@pytest.mark.parametrize(
    "missing",
    ["CANVAS_BASE_URL", "CANVAS_API_KEY", "OPENAI_API_KEY"],
)
def test_missing_variable_is_named_without_its_value(missing):
    """The error names the missing variable and never shows any value."""
    environment = {
        name: value
        for name, value in FULL_ENVIRONMENT.items()
        if name != missing
    }

    with pytest.raises(ValueError, match=missing) as error:
        load_config(environment)

    assert "secret" not in str(error.value)


def test_headers_carry_the_canvas_instance_and_key():
    """The MCP server receives the Canvas choice in the request headers."""
    config = ChatConfig("https://mcp", "https://canvas", "key", "openai")

    assert build_headers(config) == {
        "X-Canvas-Base-URL": "https://canvas",
        "X-Canvas-API-Key": "key",
    }


def test_last_answer_returns_the_final_message_text():
    """The answer shown to the teacher is the last message of the turn."""

    class Message:
        """Minimal stand-in for a LangChain message."""

        def __init__(self, content):
            """Store the content of the message.

            Parameters
            ----------
            content : str
                Text of the message.
            """
            self.content = content

    assert last_answer([Message("first"), Message("final")]) == "final"
    assert last_answer([]) == ""


def test_missing_chat_package_names_the_chat_environment(monkeypatch):
    """A broken chat environment is named, with the command to use instead."""
    monkeypatch.setitem(
        sys.modules, "langchain_mcp_adapters.client", None
    )

    message = chat_canvas_agent.missing_chat_dependency()

    assert message is not None
    assert "chat environment" in message
