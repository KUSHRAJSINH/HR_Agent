from fastmcp import FastMCP
from mcp_tools.gmail_tool import send_mail, search_messages, read_message, list_unread_emails
from mcp_tools.calendar_tool import create_event, list_events
from mcp_tools.time_tool import get_current_time
from mcp_tools.file_tool import (
    read_file, write_file, copy_file, move_file, 
    delete_file, list_files, summarize_file
)
from mcp_tools.web_tool import search
from typing import List


mcp = FastMCP("personal-agent")

@mcp.tool
def send_mail_tool(to: str, subject: str, body: str) -> str:
    """
    Send an email to a recipient.
    """
    print(f"DEBUG [Tools]: Calling send_mail_tool(to={to}, subject={subject})")
    return send_mail(to, subject, body)

@mcp.tool
def search_messages_tool(query: str) -> str:
    """
    Search for emails matching a query.
    """
    print(f"DEBUG [Tools]: Calling search_messages_tool(query={query})")
    return search_messages(query)

@mcp.tool
def read_message_tool(message_id: str) -> str:
    """
    Read the content of a specific email by its ID.
    """
    print(f"DEBUG [Tools]: Calling read_message_tool(id={message_id})")
    return read_message(message_id)


@mcp.tool
def create_event_tool(summary: str, start_time: str, end_time: str, attendees: List[str] = []) -> str:
    """
    Create a calendar event.
    start_time & end_time format: '2026-03-20T10:00:00'
    """
    print(f"DEBUG [Tools]: Calling create_event_tool(summary={summary}, start={start_time})")
    return create_event(summary, start_time, end_time, attendees)

@mcp.tool
def list_events_tool() -> str:
    print("DEBUG [Tools]: Calling list_events_tool()")
    return list_events()

@mcp.tool
def current_time_tool() -> str:
    print("DEBUG [Tools]: Calling current_time_tool()")
    return get_current_time()

@mcp.tool
def list_unread_emails_tool(max_results: int = 5) -> str:
    """
    Fetch a list of unread emails with snippets.
    Useful for summarizing new mail.
    """
    print(f"DEBUG [Tools]: Calling list_unread_emails_tool(max={max_results})")
    return list_unread_emails(max_results)



@mcp.tool
def read_file_tool(path: str) -> str:
    """
    Read the content of a file from the given path.
    Use this when user asks to open, read, or view a file.
    """
    print(f"DEBUG [Tools]: Calling read_file_tool(path={path})")
    return read_file(path)

@mcp.tool
def write_file_tool(path: str, content: str) -> str:
    """
    Write or overwrite a file with given content.
    Automatically creates parent directories if needed.
    """
    print(f"DEBUG [Tools]: Calling write_file_tool(path={path})")
    return write_file(path, content)

@mcp.tool
def copy_file_tool(src: str, dest: str) -> str:
    """
    Copy a file or directory from source to destination.
    """
    print(f"DEBUG [Tools]: Calling copy_file_tool(src={src}, dest={dest})")
    return copy_file(src, dest)

@mcp.tool
def move_file_tool(src: str, dest: str) -> str:
    """
    Move or rename a file or directory.
    """
    print(f"DEBUG [Tools]: Calling move_file_tool(src={src}, dest={dest})")
    return move_file(src, dest)

@mcp.tool
def delete_file_tool(path: str) -> str:
    """
    Delete a file or directory permanently.
    """
    print(f"DEBUG [Tools]: Calling delete_file_tool(path={path})")
    return delete_file(path)

@mcp.tool
def list_files_tool(directory: str = ".") -> list:
    """
    List files and directories in the specified path with metadata (size, type).
    """
    print(f"DEBUG [Tools]: Calling list_files_tool(dir={directory})")
    return list_files(directory)


@mcp.tool
def summarize_file_tool(path: str) -> str:
    """
    Read a file and generate a concise AI summary.
    Use when user asks to summarize or understand a file.
    """
    print(f"DEBUG [Tools]: Calling summarize_file_tool(path={path})")
    return summarize_file(path)


@mcp.tool()
def web_search(query: str):
    return search(query)

if __name__ == "__main__":
    mcp.run()
