from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import asyncio
import json
import os

from agent_service import AgentService
from mcp_tools.file_tool import list_files

app = FastAPI(title="Personal Agent API", version="2.0.0")

# CORS - allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_service = AgentService()

# In-memory connector store (persisted to connectors.json)
CONNECTORS_FILE = os.path.join(os.path.dirname(__file__), "connectors.json")
CATALOG_FILE = os.path.join(os.path.dirname(__file__), "mcp_catalog.json")

def load_connectors():
    if os.path.exists(CONNECTORS_FILE):
        try:
            with open(CONNECTORS_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading connectors.json: {e}")
            
    return [
        {
            "id": "personal-agent",
            "name": "Personal Agent",
            "command": "python",
            "args": ["server.py"],
            "transport": "stdio",
            "status": "connected",
            "tools": []
        }
    ]

def load_catalog():
    if os.path.exists(CATALOG_FILE):
        try:
            with open(CATALOG_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading mcp_catalog.json: {e}")
    return []

def save_connectors(conns):
    with open(CONNECTORS_FILE, "w") as f:
        json.dump(conns, f, indent=2)

def deduplicate_connectors():
    """Ensure no duplicate 'id' in connectors.json."""
    if not os.path.exists(CONNECTORS_FILE):
        return
    
    conns = load_connectors()
    unique_conns = {}
    for c in conns:
        # Use ID as key to deduplicate
        unique_conns[c["id"]] = c
    
    save_connectors(list(unique_conns.values()))

# --- Models ---

class ChatRequest(BaseModel):
    message: str
    thread_id: Optional[str] = "default"

class ChatResponse(BaseModel):
    status: str  # "SUCCESS" | "INTERRUPT"
    content: str
    tool_calls: List[str] = []

class ConnectorCreate(BaseModel):
    name: str
    command: str
    args: List[str] = []
    transport: str = "stdio"

class ConnectorResponse(BaseModel):
    id: str
    name: str
    command: str
    args: List[str]
    transport: str
    status: str
    tools: List[str]


# --- Startup ---

@app.on_event("startup")
async def startup_event():
    deduplicate_connectors()
    await agent_service.initialize()


# --- Chat Endpoints ---

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(api_request: Request, request: ChatRequest):
    """Send a message to the agent and get a response."""
    raw_body = await api_request.body()
    print("🔍 Raw request body:", raw_body.decode("utf-8"))
    #breakpoint()
    try:
        status, content, tool_calls = await agent_service.chat(
            [("user", request.message)],
            thread_id=request.thread_id
        )
        print(f"Chat response: status={status}, content={content}, tool_calls={tool_calls}")
        return ChatResponse(status=status, content=content, tool_calls=tool_calls)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/confirm", response_model=ChatResponse)
async def confirm_action(thread_id: Optional[str] = "default"):
    """Confirm a pending sensitive action (send email / create event)."""
   
    try:
        status, content, tool_calls = await agent_service.resume(
            confirm=True, thread_id=thread_id
        )
        return ChatResponse(status=status, content=content, tool_calls=tool_calls)
    except Exception as e:
        print(f"Error in confirm_action for thread {thread_id}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/cancel", response_model=ChatResponse)
async def cancel_action(thread_id: Optional[str] = "default"):
    """Cancel a pending sensitive action."""
    try:
        status, content, tool_calls = await agent_service.resume(
            confirm=False, thread_id=thread_id
        )
        return ChatResponse(status=status, content=content, tool_calls=tool_calls)
    except Exception as e:
        print(f"Error in cancel_action for thread {thread_id}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/chat/history")
async def clear_history(thread_id: Optional[str] = "default"):
    """Clear the conversation history for a thread."""
    agent_service.clear_thread(thread_id)
    return {"message": "Chat history cleared"}


@app.get("/chat/history/{thread_id}")
async def get_chat_history(thread_id: str):
    """Fetch the conversation history for a specific thread."""
    try:
        history = await agent_service.get_history(thread_id)
        return {"history": history}
    except Exception as e:
        print(f"Error fetching history for thread {thread_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- Tools Endpoint ---

@app.get("/tools")
async def list_tools():
    """List all available MCP tools."""
    return {"tools": agent_service.get_tools()}



# --- Connector Endpoints ---

@app.get("/connectors/catalog")
async def get_mcp_catalog():
    """List all available MCP server catalog items."""
    return load_catalog()


@app.get("/connectors", response_model=List[ConnectorResponse])
async def get_connectors():
    """List all MCP server connectors with live status."""
    conns = load_connectors()
    results = []
    
    for c in conns:
        live_data = agent_service.get_connector_live_data(c["id"])
        results.append({
            **c,
            "status": live_data["status"],
            "tools": live_data["tools"]
        })
        
    return results


@app.post("/connectors", response_model=ConnectorResponse)
async def add_connector(connector: ConnectorCreate):
    """Add a new MCP server connector."""
    conns = load_connectors()
    cid = connector.name.lower().replace(" ", "-")
    
    # Check if exists
    if any(c["id"] == cid for c in conns):
        raise HTTPException(status_code=400, detail="Connector with this name already exists.")

    new_conn = {
        "id": cid,
        "name": connector.name,
        "command": connector.command,
        "args": connector.args,
        "transport": connector.transport,
        "status": "pending",
        "tools": []
    }
    conns.append(new_conn)
    save_connectors(conns)
    
    # Reload agent seamlessly in background or await it 
    # to actually start the new connector
    await agent_service.initialize()
    
    return new_conn


@app.delete("/connectors/{connector_id}")
async def remove_connector(connector_id: str):
    """Remove an MCP server connector."""
    conns = load_connectors()
    conns = [c for c in conns if c["id"] != connector_id]
    save_connectors(conns)
    
    # Reload agent to disconnect from the removed server
    await agent_service.initialize()
    
    return {"message": f"Connector '{connector_id}' removed"}


# --- Files Endpoint ---

@app.get("/files")
async def get_files(path: str = "."):
    """List files for the UI file explorer."""
    return list_files(path)


# --- Health Check ---

@app.get("/health")
async def health():
    return {"status": "ok", "agent_ready": agent_service.agent is not None}