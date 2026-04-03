from .state import AgentState
import asyncio
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Dict, Any, List
from langchain_core.messages import ToolMessage, BaseMessage
from .mcp_client.tool_registry import tool_map
from .memory_store import get_memory, save_memory
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
import os

# Use a valid model name
"""
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    timeout=30
)"""

llm=ChatOpenAI(
        model="arcee-ai/trinity-large-preview:free",
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        temperature=0.5,
                
     )
"""llm=ChatGroq(
    model="llama-3.1-8b-instant",
    timeout=30
    )"""

SYSTEM_PROMPT = """
You are a professional personal assistant with access to Email, Calendar, GitHub, and File tools.

WORKING PRINCIPLES:
1. Grammar & Clarity: Always refine drafts.
2. Draft before sensitive actions (like sending emails) and ask for confirmation.
3. Use correct tools intelligently.
4. Always call current_time_tool before answering time-related questions.

FILE OPERATIONS:
- If a user asks to "open", "read", or "view" a file, use `read_file_tool`.
- If a user asks to "summarize" a file, use `summarize_file_tool`.
- For listing directory contents, use `list_files_tool`.
- For creating or modifying files, use `write_file_tool`.
- For repository tasks, use the GitHub server tools.

Be polite, proactive, and precise. Never assume a file path; list files if unsure.
"""

# ---- CONFIG ----
MAX_MESSAGES = 6
MAX_MEMORIES = 3


def get_model():
    """Returns the LLM bound with available tools and system prompt."""
    tools = list(tool_map.values())
    model = llm
    if tools:
        model = llm.bind_tools(tools)

    return model

def should_store(text:str):
    keywords=[
        "my name is",
        "i like",
        "i prefer",
        "my goal",
        "remeber that"
    ]

    return any(k in text.lower() for k in keywords)

from .memory_store import get_memory, save_memory


async def extract_memory_with_llm(llm, text: str):
    prompt = f"""
Extract useful long-term memory from the user's message.

Keep only important personal info like:
- name
- preferences
- goals

Message: {text}

Return a clean short sentence:
"""
    res = await llm.ainvoke(prompt)
    return res.content.strip()


async def llm_node(state: AgentState, config: dict = None):
    try:
        model = get_model()

        # ---- THREAD ID ----
        thread_id = "default"
        if config and "configurable" in config:
            thread_id = config["configurable"].get("thread_id", "default")

        # ---- LAST USER MESSAGE ----
        last_user_msg = ""
        for m in reversed(state["messages"]):
            if m.type == "human":
                last_user_msg = m.content
                break

        # ---- MEMORY RETRIEVAL (SAFE + LIMITED) ----
        memory_context = ""
        try:
            query = f"{last_user_msg} user preferences personal info"
            memories = get_memory(thread_id, query)

            if memories:
                memories = memories[:MAX_MEMORIES]  # 🔥 LIMIT MEMORY
                memory_context = "\n".join(memories)

        except Exception as e:
            print("⚠️ Memory retrieval error:", e)

        # ---- MESSAGE PREPARATION ----
        trimmed_messages = state["messages"][-MAX_MESSAGES:]  # 🔥 LIMIT CONTEXT

        system_message = SystemMessage(content=f"""
{SYSTEM_PROMPT}

### Long-Term Memory:
{memory_context if memory_context else "No stored memory"}
""")

        messages = [system_message] + trimmed_messages

        # ---- LLM CALL ----
        response = await model.ainvoke(messages)

        # ---- MEMORY SAVE (SAFE) ----
        try:
            if last_user_msg and should_store(last_user_msg):
                memory_text = await extract_memory_with_llm(model, last_user_msg)
                save_memory(thread_id, memory_text)
        except Exception as e:
            print("⚠️ Memory save error:", e)

        # ---- RETURN (CRITICAL) ----
        return {
            "messages": state["messages"] + [response]
        }

    except Exception as e:
        print("🔥 LLM NODE CRASH:", e)

        return {
            "messages": state["messages"] + [
                AIMessage(content=f"Error: {str(e)}")
            ]
        }

async def tool_node(state: AgentState):
    """
    Executes tool calls from the last LLM message.
    """
    messages = state["messages"]
    last_msg = messages[-1]

    tool_calls = getattr(last_msg, "tool_calls", [])
    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
         tool_calls = last_msg.tool_calls

    if not tool_calls:
        return {"messages": []}

    results = []

    for call in tool_calls:
        tool_name = call.get("name")
        tool_args = call.get("args", {})
        tool_id = call.get("id", tool_name)

        tool = tool_map.get(tool_name)

        if not tool:
            results.append(
                ToolMessage(
                    content=f"Tool '{tool_name}' not found.",
                    tool_call_id=tool_id,
                )
            )
            continue

        try:
            try:
                if asyncio.iscoroutinefunction(tool.ainvoke):
                    output = await tool.ainvoke(tool_args)
                else:
                    output = tool.invoke(tool_args)
            except Exception as e:
                output = f"Tool execution failed: {str(e)}"
            
            # Simple content extraction
            if hasattr(output, "content"):
                content = output.content
            else:
                content = str(output)

            results.append(
                ToolMessage(
                    content=content,
                    tool_call_id=tool_id,
                )
            )

        except Exception as e:
            results.append(
                ToolMessage(
                    content=f"Error in tool '{tool_name}': {str(e)}",
                    tool_call_id=tool_id,
                )
            )

    return {
    "messages": state["messages"] + results
}