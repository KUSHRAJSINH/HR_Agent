tool_map = {}

def register_tools(tools):
    global tool_map
    tool_map.clear()
    tool_map.update({tool.name: tool for tool in tools})
    return tool_map