import asyncio
import os
import sys
from typing import List, Tuple, Optional, Dict, Any
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

# Add the langgraph directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
lg_path = os.path.join(current_dir, "langgraph_flow")
if lg_path not in sys.path:
    sys.path.insert(0, lg_path)

# Import local modules from the langgraph folder
# We use direct imports since lg_path is at the top of sys.path
from langgraph_flow.graph import build_graph
from langgraph_flow.mcp_initializer import initialize_agent  # Avoid name collision
from langgraph_flow.mcp_client.tool_registry import tool_map
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

SENSITIVE_TOOLS = {"send_mail_tool", "create_event_tool"}

class AgentService:
    def __init__(self):
        self.agent = None
        self._tools_info: Dict[str, List[str]] = {}
        self._server_status: Dict[str, str] = {}
        # We will initialize this in initialize()
        self._checkpointer = None

    async def initialize(self):
        """Initializes the custom LangGraph agent and MCP clients."""
        print("[AgentService] Initializing LangGraph Agent...")
        
        # Initialize persistent checkpointer if not already done
        if not self._checkpointer:
            db_path = os.path.join(os.path.dirname(__file__), "checkpoints.sqlite")
            self._checkpointer_cm = AsyncSqliteSaver.from_conn_string(db_path)
            self._checkpointer = await self._checkpointer_cm.__aenter__()

        # 1. First, pre-populate statuses from connectors.json so UI doesn't stay 'pending'
        import json
        conn_path = os.path.join(os.path.dirname(__file__), "connectors.json")
        conns = []
        if os.path.exists(conn_path):
            try:
                with open(conn_path, "r") as f:
                    conns = json.load(f)
                    for c in conns:
                        cid = c["id"]
                        self._server_status[cid] = "pending" # resetting to pending before we try
                        self._tools_info[cid] = []
            except Exception as e:
                print(f"[AgentService] Error reading connectors.json: {e}")

        # 2. Try to initialize the MCP clients
        success = await initialize_agent()
        
        if success:
            # We want to associate tools with their respective connectors
            # Since register_tools clears/updates the tool_map, we can inspect 
            # the client to see what tools each server has.
            
            # The tool_map has ALL tools now.
            flat_tools = list(tool_map.values())
            
            # For now, let's try a heuristic: if tool_map is handled by MultiServerMCPClient, 
            # we can't easily see which tool belongs where without re-fetching from each individual server logic.
            # But we can at least try to distribute them or fetch them separately if needed.
            
            # IMPROVEMENT: If we have multiple connectors, we should really be identifying them.
            # Let's check if we can get tools PER server.
            
            for cid in self._server_status.keys():
                self._server_status[cid] = "connected"
                # If cid is personal-agent, we know which tools it has (roughly)
                # For now, if we have multiple, let's just make sure they aren't all empty.
                if cid == "personal-agent":
                    # Personal agent tools usually start with common prefixes or we can just filter
                    self._tools_info[cid] = [t.name for t in flat_tools if not t.name.startswith("github")]
                elif "github" in cid:
                    self._tools_info[cid] = [t.name for t in flat_tools if t.name.startswith("github")]
                else:
                    # Fallback: just put them all for now or leave empty if unknown
                    if len(conns) == 1:
                        self._tools_info[cid] = [t.name for t in flat_tools]

            print(f"[AgentService] Loaded {len(flat_tools)} tools total.")
        else:
            # If initialization failed (e.g. server crash), mark errors
            for c in conns:
                cid = c["id"]
                if c.get("enabled", True):
                    # If we have 0 tools but initialization returned False, it's likely an error
                    self._server_status[cid] = "error"
            print("[AgentService] Failed to initialize MCP tools.")

        # Build the graph
        self.agent = build_graph(checkpointer=self._checkpointer)

    def get_tools(self) -> List[str]:
        """Returns a flat list of all tool names."""
        flat_tools = []
        for tools in self._tools_info.values():
            flat_tools.extend(tools)
        return list(set(flat_tools))

    def get_connector_live_data(self, connector_id: str) -> Dict[str, Any]:
        """Returns live status and tools for a specific connector."""
        return {
            "status": self._server_status.get(connector_id, "pending"),
            "tools": self._tools_info.get(connector_id, [])
        }

    def _make_config(self, thread_id: str) -> dict:
        return {"configurable": {"thread_id": thread_id}}

    async def get_history(self, thread_id: str = "default") -> List[Dict[str, Any]]:
        """Retrieves formatted message history for a thread."""
        config = self._make_config(thread_id)
        state = await self.agent.aget_state(config)
        
        if not state or "messages" not in state.values:
            return []
            
        messages = state.values["messages"]
        formatted = []
        
        for msg in messages:
            role = "user" if isinstance(msg, HumanMessage) else "assistant"
            
            # Extract content text
            content = msg.content
            if isinstance(content, list):
                content = "\n".join(c["text"] for c in content if c.get("type") == "text")
            
            # Extract tool calls if assistant
            tool_calls = []
            if role == "assistant" and hasattr(msg, "tool_calls"):
                tool_calls = [tc["name"] for tc in msg.tool_calls]
            
            # Determine status
            status = "SUCCESS"
            if role == "assistant" and not content and tool_calls:
                # If it's a message that only has tool calls, it might have been an interrupt
                pass 

            formatted.append({
                "role": role,
                "content": content,
                "tool_calls": tool_calls,
                "status": "SUCCESS", # Default to success for history
                "timestamp": getattr(msg, "response_metadata", {}).get("created_at", None)
            })
            
        return formatted

    def clear_thread(self, thread_id: str = "default"):
        """Clears the conversation history for a thread by resetting the checkpoint."""
        print(f"[AgentService] Clearing/Resetting thread: {thread_id}")
        # To truly clear in MemorySaver, we'd need to manipulate the internal store 
        # but for now, we'll just let the checkpointer persist.
        # Actually, if we want to "clear" it for the user, we just return empty history.
        # A workaround for MemorySaver is to just "forget" it.

    async def _run_agent_loop(self, messages, thread_id: str = "default") -> Tuple[str, str, List[str]]:
        config = self._make_config(thread_id)
        #breakpoint()
        # Determine if we have new messages or if we are resuming
        input_state = {"messages": messages} if messages is not None else None
        
        # We use astream to capture the latest state
        result_state = None
        async for event in self.agent.astream(input_state, config=config, stream_mode="values"):
            result_state = event

        if not result_state or "messages" not in result_state:
            print("⚠️ [AgentService] No result state found. This usually means the session was lost.")
            return "SUCCESS", "I'm sorry, I lost track of that action. Could you please start again?", []

        # Check for interruption
        state = await self.agent.aget_state(config)
        
        last_msg = result_state["messages"][-1]
        content = last_msg.content
        if isinstance(content, list):
            content = "\n".join(c["text"] for c in content if c.get("type") == "text")

        if state.next:
            # Paused before tool execution
            tool_calls = getattr(last_msg, "tool_calls", [])
            tool_names = [tc["name"] for tc in tool_calls] if tool_calls else []
            return "INTERRUPT", content, tool_names
        
        return "SUCCESS", content, []

    async def chat(self, messages, thread_id: str = "default") -> Tuple[str, str, List[str]]:
        """Handles a new chat message."""
        # Convert list of tuples/dicts to HumanMessage if needed
        #breakpoint()
        formatted_messages = []
        for role, text in messages:
            if role == "user":
                formatted_messages.append(HumanMessage(content=text))
            else:
                formatted_messages.append(AIMessage(content=text))
                
        return await self._run_agent_loop(formatted_messages, thread_id)

    async def resume(self, confirm: bool = True, thread_id: str = "default") -> Tuple[str, str, List[str]]:
        """Resumes the agent after an interrupt."""
        if not confirm:
            # If cancelled, we send a cancellation message
            cancel_msg = [HumanMessage(content="Cancel that action. Do not proceed.")]
            return await self._run_agent_loop(cancel_msg, thread_id)
            
        # Resuming with None tells LangGraph to continue from the checkpoint
        return await self._run_agent_loop(None, thread_id)
    