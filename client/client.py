"""
Client: Microsoft Agent Framework + local Ollama model + MCP server.

The agent's "brain" is a model running locally via Ollama (e.g. llama3.1,
qwen2.5), using the native OllamaChatClient from agent-framework-ollama.
This talks to the Ollama server directly (not through the OpenAI-
compatible shim), which is the more idiomatic option once that package
is installed.

The MCP server (get_weather, convert_currency) is plugged in as a tool
using MCPStdioTool — the framework launches it as a subprocess and talks
to it over stdio, same as before.

Note: as of agent-framework-core 1.0.0b260210+, the class formerly called
ChatAgent was renamed to Agent, and its `chat_client` param was renamed to
`client`. This file uses the current names.

Install:
    uv add agent-framework-ollama

Make sure Ollama is running locally and you've pulled a tool-capable model:
    ollama pull llama3.1
    ollama serve   (usually already running as a background service)

Run:
    uv run client/client.py
"""

import asyncio
import os
import sys

from agent_framework import Agent, MCPStdioTool
from agent_framework.ollama import OllamaChatClient

# Path to the existing MCP server script (unchanged from the earlier setup)
SERVER_SCRIPT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "server",
    "weather_currency_server.py",
)

# Any tool-calling-capable model you've pulled in Ollama
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1")
# Only needed if Ollama isn't running on the default localhost:11434
OLLAMA_HOST = os.environ.get("OLLAMA_HOST")


async def main():
    # Wraps our existing MCP server as a tool the agent can call.
    # The framework spawns it as a subprocess over stdio, exactly like
    # the raw MCP client did before — same server file, no changes needed.
    weather_currency_tool = MCPStdioTool(
        name="weather-currency",
        command=sys.executable,
        args=[SERVER_SCRIPT_PATH],
        description="Tools for checking weather and converting currencies",
    )

    # Local Ollama model instead of a cloud LLM API.
    # host is optional -- defaults to http://localhost:11434 if not set.
    chat_client = OllamaChatClient(model_id=OLLAMA_MODEL, host=OLLAMA_HOST)

    async with Agent(
        client=chat_client,
        name="WeatherCurrencyAssistant",
        instructions=(
            "You are a helpful assistant that can check current weather "
            "and convert between currencies using the available tools."
        ),
        tools=weather_currency_tool,
    ) as agent:
        print(f"\nConnected. Using local Ollama model: {OLLAMA_MODEL}")
        print("Weather & Currency Assistant — type 'quit' to exit")

        while True:
            query = input("\nYou: ").strip()
            if query.lower() in ("quit", "exit"):
                break
            if not query:
                continue

            try:
                response = await agent.run(query)
                print(f"\nAssistant: {response.text}")
            except Exception as e:
                print(f"\n[Error] {e}")


if __name__ == "__main__":
    asyncio.run(main())