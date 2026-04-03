from fastmcp import FastMCP
mcp = FastMCP("test")

@mcp.tool()
def test_tool() -> str:
    return "test"

import inspect
print([name for name in dir(mcp) if not name.startswith('__')])
