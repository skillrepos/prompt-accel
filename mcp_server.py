# mcp_server.py - MCP prompt server (FastMCP 4.x, streamable HTTP)
#
# Serves three MCP *prompts* (server-side prompt templates) and one
# *resource* that tells clients which model to use.
# In MCP, prompts, resources, and tools are three separate building blocks:
#   - prompts   = reusable prompt templates the client asks for by name
#   - resources = read-only data the client can fetch
#   - tools     = functions the model can call
# This server only needs the first two.
from fastmcp import FastMCP

# ANSI color codes
BLUE = "\033[94m"
GREEN = "\033[92m"
RESET = "\033[0m"

server = FastMCP("prompt-server")

# ───────────────────────────────────────────────
# Prompts - each returns the finished prompt text (sent as one user message)
# ───────────────────────────────────────────────

@server.prompt("summarize")
def prompt_summarize(text: str) -> str:
    """You are a helpful assistant. Summarize the following text in one sentence."""
    print(f"{BLUE}[PROMPT REQUEST] summarize called with text: {text!r}{RESET}")
    result = (
        "You are a helpful assistant. Summarize the following text in one sentence.\n\n"
        f"{text}"
    )
    print(f"{GREEN}[PROMPT RETURN] summarize response: {result}{RESET}")
    return result

@server.prompt("reword")
def prompt_reword(text: str) -> str:
    """You are a helpful assistant. Reword the following text using clearer and simpler language."""
    print(f"{BLUE}[PROMPT REQUEST] reword called with text: {text!r}{RESET}")
    result = (
        "You are a helpful assistant. Reword the following text using clearer and simpler language.\n\n"
        f"{text}"
    )
    print(f"{GREEN}[PROMPT RETURN] reword response: {result}{RESET}")
    return result

@server.prompt("expand")
def prompt_expand(text: str) -> str:
    """You are a helpful assistant. Expand on the following idea with additional detail and explanation."""
    print(f"{BLUE}[PROMPT REQUEST] expand called with text: {text!r}{RESET}")
    result = (
        "You are a helpful assistant. Expand on the following idea with additional detail and explanation.\n\n"
        f"{text}"
    )
    print(f"{GREEN}[PROMPT RETURN] expand response: {result}{RESET}")
    return result

# ───────────────────────────────────────────────
# Resource - lets the client discover the model to use
# ───────────────────────────────────────────────

@server.resource("resource://model")
def model_name() -> dict:
    print(f"{BLUE}[RESOURCE REQUEST] model_name requested{RESET}")
    result = {"model": "granite4:3b"}
    print(f"{GREEN}[RESOURCE RETURN] model_name response: {result}{RESET}")
    return result

# ───────────────────────────────────────────────
# Entry point - serve over streamable HTTP at http://127.0.0.1:8000/mcp
# ───────────────────────────────────────────────

if __name__ == "__main__":
    print(f"{BLUE}Starting MCP prompt server on http://127.0.0.1:8000/mcp ...{RESET}")
    server.run(transport="streamable-http", host="127.0.0.1", port=8000)
