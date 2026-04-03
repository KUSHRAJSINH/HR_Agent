import asyncio
import os
import sys

# Add the backend directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_path = os.path.join(current_dir, "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from agent_service import AgentService

async def test_confirm():
    service = AgentService()
    print("Initializing service...")
    await service.initialize()
    
    thread_id = "test-confirm-" + os.urandom(4).hex()
    print(f"Testing confirmation with thread_id: {thread_id}")
    
    # Send a message that triggers a tool (e.g. current_time_tool is safe)
    # Actually, sensitive tools trigger interrupts.
    # SENSITIVE_TOOLS = {"send_mail_tool", "create_event_tool"}
    
    msg = "Send an email to boss@example.com saying hello"
    print(f"Sending message: {msg}")
    status, content, tool_calls = await service.chat([("user", msg)], thread_id=thread_id)
    print(f"Chat status: {status}, Tool calls: {tool_calls}")
    
    if status == "INTERRUPT":
        print("Interrupt received. Confirming...")
        # Now test resume/confirm
        status2, content2, tool_calls2 = await service.resume(confirm=True, thread_id=thread_id)
        print(f"Resume status: {status2}")
        print(f"Resume content: {content2[:100]}...")
    else:
        print("No interrupt received. Tool might not have been triggered or prompt didn't lead to it.")

    print("Verification complete.")

if __name__ == "__main__":
    asyncio.run(test_confirm())
