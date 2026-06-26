"""
Shared configuration for the project: paths, model settings, and server
ports. Both mcp_server.py (indirectly, via devui.py) and devui.py read
from this file, so there's one place to change settings instead of many.
"""

import os

# --- Paths -------------------------------------------------------------

# Root directory of the whole project (folder this file lives in)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Path to the MCP server script -- launched as a subprocess by devui.py
SERVER_SCRIPT_PATH = os.path.join(PROJECT_ROOT, "server", "mcp_server.py")

# --- Ollama / model settings --------------------------------------------

# Any tool-calling-capable model you've pulled in Ollama
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1")

# Only needed if Ollama isn't running on the default localhost:11434
OLLAMA_HOST = os.environ.get("OLLAMA_HOST")

# --- Agent settings ------------------------------------------------------

AGENT_NAME = "WeatherCurrencyAssistant"

AGENT_INSTRUCTIONS = (
    "You are a helpful assistant that can check current weather "
    "and convert between currencies using the available tools."
)

# --- DevUI settings --------------------------------------------------------

DEVUI_HOST = os.environ.get("DEVUI_HOST", "127.0.0.1")
DEVUI_PORT = int(os.environ.get("DEVUI_PORT", "8001"))
DEVUI_AUTO_OPEN = True
DEVUI_AUTH_ENABLED = False