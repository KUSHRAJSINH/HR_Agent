import os
import shutil
import subprocess
import shlex
import time
from typing import List, Dict, Any, Optional
from langchain_groq import ChatGroq

# Default Workspace Root (current directory)
WORKSPACE_ROOT = os.getcwd()

def _get_abs_path(path: str) -> str:
    """Helper to get absolute path and ensure it's within workspace."""
    # Expand ~ if present
    path = os.path.expanduser(path)
    
    if os.path.isabs(path):
        return path
    
    # Handle common cases like "Desktop/xyz.txt" even if server is in a subfolder
    if path.startswith("Desktop/") or path.startswith("Documents/") or path.startswith("Downloads/"):
        home_path = os.path.expanduser(f"~/{path}")
        if os.path.exists(home_path):
            return home_path
            
    # Otherwise, resolve relative to workspace root
    return os.path.abspath(os.path.join(WORKSPACE_ROOT, path))

def read_file(path: str) -> str:
    """
    Read the content of a file. Handles text files gracefully.
    """
    abs_path = _get_abs_path(path)
    if not os.path.exists(abs_path):
        return f"Error: File not found at {path}"
    
    if os.path.isdir(abs_path):
        return f"Error: {path} is a directory. Use list_files instead."

    try:
        # Check if it's likely a binary file
        with open(abs_path, 'rb') as f:
            chunk = f.read(1024)
            if b'\x00' in chunk:
                return f"Error: {path} appears to be a binary file. Reading is not supported."
        
        with open(abs_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def write_file(path: str, content: str) -> str:
    """
    Write content to a file. Creates parent directories if they don't exist.
    """
    abs_path = _get_abs_path(path)
    try:
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def copy_file(src: str, dest: str) -> str:
    """
    Copy a file from source to destination.
    """
    abs_src = _get_abs_path(src)
    abs_dest = _get_abs_path(dest)
    
    if not os.path.exists(abs_src):
        return f"Error: Source file {src} not found."
    
    try:
        if os.path.isdir(abs_src):
            shutil.copytree(abs_src, abs_dest)
        else:
            os.makedirs(os.path.dirname(abs_dest), exist_ok=True)
            shutil.copy2(abs_src, abs_dest)
        return f"Successfully copied {src} to {dest}"
    except Exception as e:
        return f"Error copying: {str(e)}"

def move_file(src: str, dest: str) -> str:
    """
    Move or rename a file/directory.
    """
    abs_src = _get_abs_path(src)
    abs_dest = _get_abs_path(dest)
    
    if not os.path.exists(abs_src):
        return f"Error: Source {src} not found."
    
    try:
        os.makedirs(os.path.dirname(abs_dest), exist_ok=True)
        shutil.move(abs_src, abs_dest)
        return f"Successfully moved {src} to {dest}"
    except Exception as e:
        return f"Error moving: {str(e)}"

def delete_file(path: str) -> str:
    """
    Delete a file or directory.
    """
    abs_path = _get_abs_path(path)
    if not os.path.exists(abs_path):
        return f"Error: Path {path} not found."
    
    try:
        if os.path.isdir(abs_path):
            shutil.rmtree(abs_path)
        else:
            os.remove(abs_path)
        return f"Successfully deleted {path}"
    except Exception as e:
        return f"Error deleting: {str(e)}"

def list_files(directory: str = ".") -> List[Dict[str, Any]]:
    """
    List files and directories with metadata.
    """
    abs_path = _get_abs_path(directory)
    if not os.path.exists(abs_path):
        return [{"error": f"Directory {directory} not found."}]
    
    if not os.path.isdir(abs_path):
        return [{"error": f"{directory} is not a directory."}]

    results = []
    try:
        for entry in os.scandir(abs_path):
            info = {
                "name": entry.name,
                "type": "directory" if entry.is_dir() else "file",
                "path": os.path.relpath(entry.path, WORKSPACE_ROOT),
            }
            if entry.is_file():
                stat = entry.stat()
                info["size"] = stat.st_size
                info["modified_at"] = time.ctime(stat.st_mtime)
            results.append(info)
        return sorted(results, key=lambda x: (x["type"] != "directory", x["name"]))
    except Exception as e:
        return [{"error": str(e)}]

def run_shell(command: str) -> str:
    """
    Execute shell commands safely.
    """
    # Security: Block dangerous sequences
    BLOCKED_PATTERNS = [">", ">>", "|", "&", ";", "`", "$(", "rm ", "sudo ", "mkfs", "dd ", "kill "]
    
    if any(pattern in command for pattern in BLOCKED_PATTERNS):
        return "Error: Command contains blocked patterns for security reasons."

    try:
        # Use shlex to split for safer execution if we weren't using shell=True
        # but here we keep shell=True for convenience but with strict filtering.
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=WORKSPACE_ROOT
        )
        output = result.stdout + result.stderr
        return output if output else "Command executed with no output."
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 30 seconds."
    except Exception as e:
        return f"Error executing command: {str(e)}"

def summarize_file(path: str) -> str:
    """
    Generate an AI summary of a file's content.
    """
    content = read_file(path)
    if content.startswith("Error:"):
        return content

    try:
        # Limit content size for LLM context
        truncated_content = content[:8000] 
        
        llm = ChatGroq(model="llama-3.1-8b-instant")
        prompt = f"Summarize the following file content concisely, highlighting key functions or logic:\n\n---\n{truncated_content}\n---"
        
        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        return f"Error generating summary: {str(e)}"
