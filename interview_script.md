# Personal AI Agent - Interview Presentation Script

This script is designed to help you confidently explain your Personal AI Agent project in an interview setting. It is structured to walk the interviewer through the architecture, key features, and your technical decision-making process.

> **TIP:** Before the interview, read through this script a few times. You don't need to memorize it word-for-word, but understanding the flow will help you sound natural and confident.

---

## 1. Introduction & The "Elevator Pitch" (1-2 minutes)

**You:**
"For my project, I built an extensible **Personal AI Agent** designed to automate daily workflows like managing emails, scheduling calendar events, and handling local files. 

The core problem I wanted to solve was building an agent that wasn't just a basic chatbot, but a system that could **safely execute real-world actions** while allowing for infinite scalability when it comes to adding new capabilities.

To achieve this, I built the backend using **FastAPI** and **LangGraph**, and used the **Model Context Protocol (MCP)** to dynamically manage tools. The frontend is built with **React** and **Vite**, providing a clean, responsive chat interface."

---

## 2. High-Level Architecture (2-3 minutes)

**You:**
"Let me walk you through the architecture. The system is split into two main parts:

**1. The React Frontend:** 
It provides the user interface for chatting with the agent and dynamically adding or removing tool connectors. I used Vite for fast development and React Router for navigation. 

**2. The FastAPI Backend:**
The backend is where the magic happens. It exposes REST endpoints for the chat interface and handles state management. Inside the backend, the core reasoning loop is powered by **LangGraph**.

I chose LangGraph because it allows me to define the agent's workflow as a state machine. The graph has two main nodes:
*   An **LLM Node** that decides what to say or which tools to call.
*   A **Tool Node** that executes those requested actions.

By using LangGraph, I gained precise control over the execution loop, which brings me to one of the most critical features of the project: **Human-in-the-Loop safety**."

---

## 3. Key Feature: Human-in-the-Loop & Safety (2 minutes)

**You:**
"When an AI has the ability to send emails or create calendar invites, you can't just let it run autonomously without oversight. 

I implemented a **Human-in-the-Loop** mechanism using LangGraph's checkpointer. I configured the graph to interrupt execution *before* the Tool Node if a sensitive action is queued. 

Here’s how it works:
1. The user asks the agent to send an email.
2. The LLM drafts the email and requests the `send_mail_tool`.
3. LangGraph pauses the execution and saves the current state into an **async SQLite database**.
4. The backend returns an `INTERRUPT` status to the frontend.
5. The UI shows the user exactly what the agent wants to do. The user can then click **Confirm** or **Cancel**.
6. If confirmed, the backend hits a `/chat/confirm` endpoint, resuming the LangGraph workflow right from where it paused, and executing the tool."

---

## 4. Key Feature: Extensibility via Model Context Protocol (MCP) (2 minutes)

**You:**
"Another major focus was extensibility. Instead of hardcoding all the tools directly into the agent, I integrated the **Model Context Protocol (MCP)**. 

MCP is a standardization protocol that allows AI models to connect to external data sources and tools seamlessly. 

I built a built-in Python server using `fastmcp` that exposes core tools like Gmail, Calendar, local file manipulation, and web search. But more importantly, through the React frontend, a user can dynamically attach any standard MCP server—like a GitHub connector or a Brave Search connector. 

The backend dynamically registers these new tools into the LangGraph LLM Node, meaning the agent instantly gains new capabilities without requiring a code redeploy or server restart."

---

## 5. Key Feature: Long-Term Memory (1 minute)

**You:**
"Finally, to make it a true *personal* assistant, I implemented a custom **Long-Term Memory** extraction system. 

When a user sends a message, a background process checks if it contains personal preferences or goals. If it does, a secondary LLM prompt extracts the core fact—like 'User prefers morning meetings'—and saves it to a persistent memory store. 

Whenever the main LLM Node runs, it injects these retrieved memories into the System Prompt so the agent always has personal context."

---

## 6. Wrap Up & Future Improvements (1 minute)

**You:**
"To wrap up, this project allowed me to dive deep into agentic frameworks, state management with LangGraph, and dynamic protocol integration with MCP. 

If I had more time, I would expand the system by adding multi-agent collaboration, where specialized sub-agents handle specific domains (like a dedicated 'Coding Agent' or 'Scheduling Agent') instead of a single LLM handling everything.

I'd be happy to dive deeper into the code or explain how I built specific components like the async tool execution or the SQLite checkpointer."

---

## Anticipated Questions to Prepare For

Be ready to answer these if the interviewer probes deeper:

1. **Why did you choose LangGraph over standard LangChain Agents or AutoGen?**
   * *Answer:* Because LangGraph treats the agent workflow as a cyclical graph/state machine. It makes state persistence (the SQLite checkpointer) and human-in-the-loop interruptions incredibly easy and reliable compared to older agent frameworks.
2. **How does the Model Context Protocol (MCP) work under the hood in your app?**
   * *Answer:* It runs external servers (like a python or node process) via standard I/O (stdio transport). My backend communicates with these servers, requests their available tools, and binds them to the LLM (like `llm.bind_tools()`).
3. **How do you handle LLM context windows getting too large?**
   * *Answer:* In my `llm_node`, I implemented context limiting by only injecting the last 6 messages (`MAX_MESSAGES = 6`) and limiting memory context to the top 3 relevant facts (`MAX_MEMORIES = 3`).
