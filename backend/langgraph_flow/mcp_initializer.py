from .mcp_client.client import MCPClientManager
from .mcp_client.tool_registry import register_tools
import logging

logger = logging.getLogger(__name__)

async def initialize_agent():
    """
    Initializes MCP clients and registers tools.
    """
    try:
        mcp = MCPClientManager()
        await mcp.initialize()

        tools = await mcp.get_tools()
        register_tools(tools)
        
        logger.info(f"Successfully registered {len(tools)} tools.")
        return True
    except Exception as e:
        logger.warning(f"Failed to initialize agent (maybe no connectors?): {e}")
        return False
    

