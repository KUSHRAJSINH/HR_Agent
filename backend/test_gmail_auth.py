import sys
import os
# Add backend to path
sys.path.append(os.path.join(os.getcwd(), "backend"))

try:
    from mcp_tools.gmail_tool import get_creds
except ImportError:
    # If run from root
    try:
        from backend.mcp_tools.gmail_tool import get_creds
    except ImportError:
        print("Could not import get_creds. Are you in the backend or project root directory?")
        sys.exit(1)

try:
    print("Testing get_creds()...")
    creds = get_creds()
    if creds and creds.valid:
        print("✅ Creds loaded and valid!")
    else:
        print("⚠️ Creds loaded but NOT valid (expecting OAuth flow to start).")
except Exception as e:
    print(f"❌ Error: {e}")
    