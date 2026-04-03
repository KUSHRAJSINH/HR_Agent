# Personal Agent Backend

This is the backend for the Personal AI Agent, powered by LangGraph, FastAPI, and Model Context Protocol (MCP).

## Adding an MCP Connector via the UI

You can dynamically manage Model Context Protocol servers via the frontend connectors dashboard.
When you add a connector through the UI, it's saved automatically and the agent reconnects in the background.

### Adding a standard Pre-built Server (e.g. Github, Brave Search)
If you want to add a standard pre-built MCP server, use the `npx` command:
- **Connector Name:** `Github Server`
- **Command:** `npx`
- **Arguments:** First type `-y` and click `+ Add Argument`, then type `@modelcontextprotocol/server-github` (or whichever server)
- **Transport:** `stdio`

### Adding a Custom Python Server
If you ever want to add your own custom Python-based MCP server (just like `personal-agent`):
- **Connector Name:** `My Second Agent`
- **Command:** `python`
- **Arguments:** The file path to your server script (e.g. `path/to/my_server.py`)
- **Transport:** `stdio`
    