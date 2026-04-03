import asyncio
import os
import sys

# Add the backend directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_path = os.path.join(current_dir, "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from agent_service import AgentService

async def test_fixes():
    service = AgentService()
    print("Initializing service...")
    await service.initialize()
    
    thread_id = "test-thread-" + os.urandom(4).hex()
    print(f"Testing with thread_id: {thread_id}")
    
    # Test chat
    print("Sending message...")
    status, content, tool_calls = await service.chat([("user", "Hello")], thread_id=thread_id)
    print(f"Chat status: {status}")
    
    # Test get_history (now async)
    print("Fetching history...")
    history = await service.get_history(thread_id)
    print(f"History length: {len(history)}")
    for msg in history:
        print(f" - {msg['role']}: {msg['content'][:50]}...")
        
    print("Verification complete.")

if __name__ == "__main__":
    asyncio.run(test_fixes())
