"""
DevUI entry point: launches the Weather & Currency agent inside
Microsoft Agent Framework's DevUI -- a local web UI for testing agents
interactively in the browser.

All paths, ports, and model settings now live in config.py.

Run:
    uv run devui.py

Then open the browser at the URL it prints (defaults to
http://127.0.0.1:8080), or it will auto-open for you.
"""

import sys

from agent_framework import Agent, MCPStdioTool
from agent_framework.devui import serve
from agent_framework.ollama import OllamaChatClient

import config


def build_agent() -> Agent:
    weather_currency_tool = MCPStdioTool(
        name="weather-currency",
        command=sys.executable,
        args=[config.SERVER_SCRIPT_PATH],
        description="Tools for checking weather and converting currencies",
    )

    chat_client = OllamaChatClient(
        model=config.OLLAMA_MODEL,
        host=config.OLLAMA_HOST,
    )

    return Agent(
        client=chat_client,
        name=config.AGENT_NAME,
        instructions=config.AGENT_INSTRUCTIONS,
        tools=weather_currency_tool,
    )


def main():
    agent = build_agent()

    print(f"Starting DevUI with Ollama model: {config.OLLAMA_MODEL}")
    print(f"Open: http://{config.DEVUI_HOST}:{config.DEVUI_PORT}")

    serve(
        entities=[agent],
        port=config.DEVUI_PORT,
        host=config.DEVUI_HOST,
        auto_open=config.DEVUI_AUTO_OPEN,
        auth_enabled=config.DEVUI_AUTH_ENABLED,
    )


if __name__ == "__main__":
    main()