from typing import TypedDict, List, Annotated
import operator
# Checkpointer (MemorySaver) is created in graph.py — no import needed here
from langchain_core.messages import BaseMessage
from dotenv import load_dotenv
load_dotenv()


class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    
    






