import json
import os
import sys
from langchain_mcp_adapters.client import MultiServerMCPClient

class MCPClientManager:
    def __init__(self,config_path="connectors.json"):
        self.config_path=config_path
        self.client= None

    
    def load_configs(self):
        # Determine the absolute path to the backend directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        backend_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
        
        config_path = os.path.join(backend_dir, self.config_path)
        
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                conns = json.load(f)

            # ✅ filter enabled connectors and use absolute paths for commands if possible
            enabled_conns = [c for c in conns if c.get("enabled", True)]

            configs = {}
            for c in enabled_conns:
                cmd = c["command"]
                if cmd == "python":
                    cmd = sys.executable
                
                configs[c["id"]] = {
                    "command": cmd,
                    "args": [os.path.join(backend_dir, arg) if arg.endswith(".py") else arg for arg in c["args"]],
                    "transport": c.get("transport", "stdio"),
                }
            return configs

        # fallback
        return {
            "personal-agent": {
                "command": "python",
                "args": ["server.py"],
                "transport": "stdio",
            }
        }
    
    async def initialize(self):
        configs = self.load_configs()
        self.client = MultiServerMCPClient(configs)

    async def get_tools(self):
        return await self.client.get_tools()