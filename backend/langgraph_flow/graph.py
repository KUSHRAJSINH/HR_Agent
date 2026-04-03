from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from .state import AgentState
from .node import llm_node, tool_node

def should_continue(state: AgentState):
    last_msg = state["messages"][-1]

    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        return "tool"

    return "end"

def build_graph(checkpointer=None):
    builder = StateGraph(AgentState)

    builder.add_node("llm", llm_node)
    builder.add_node("tool", tool_node)

    builder.set_entry_point("llm")

    builder.add_conditional_edges(
        "llm",
        should_continue,
        {
            "tool": "tool",
            "end": END,
        }
    )

    builder.add_edge("tool", "llm")

    # Compile with interrupt_before=["tool"]
    return builder.compile(
        checkpointer=checkpointer,
        interrupt_before=["tool"]
    )