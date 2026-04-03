import asyncio
import logging
from langchain_mcp_adapters.client import MultiServerMCPClient

logging.basicConfig(level=logging.DEBUG)

async def main():
    try:
        print("Starting client...")
        client = MultiServerMCPClient({
            "test": {
                "command": "../.venv/bin/python",
                "args": ["server.py"],
                "transport": "stdio"
            }
        })
        print("Getting tools...")
        tools = await client.get_tools()
        print(">>> MCP Client got tools:", [t.name for t in tools])
    except Exception as e:
        print("EXCEPTION:", e)

asyncio.run(main())
