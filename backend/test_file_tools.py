import os
from mcp_tools.file_tool import (
    read_file, write_file, copy_file, move_file, 
    delete_file, list_files, run_shell
)

def test_file_operations():
    test_file = "test_data.txt"
    test_content = "Hello, MCP world!"
    
    print("--- Testing File Operations ---")
    
    # 1. Write
    print(f"Writing to {test_file}...")
    res = write_file(test_file, test_content)
    print(res)
    
    # 2. Read
    print(f"Reading from {test_file}...")
    content = read_file(test_file)
    print(f"Content: {content}")
    assert content == test_content
    
    # 3. List
    print("Listing files...")
    files = list_files(".")
    file_names = [f["name"] for f in files]
    print(f"Files found: {file_names}")
    assert test_file in file_names
    
    # 4. Copy
    copy_dest = "test_data_copy.txt"
    print(f"Copying {test_file} to {copy_dest}...")
    res = copy_file(test_file, copy_dest)
    print(res)
    assert os.path.exists(copy_dest)
    
    # 5. Move
    move_dest = "test_data_moved.txt"
    print(f"Moving {copy_dest} to {move_dest}...")
    res = move_file(copy_dest, move_dest)
    print(res)
    assert os.path.exists(move_dest)
    assert not os.path.exists(copy_dest)
    
    # 6. Shell
    print("Running shell command 'echo Testing Shell'...")
    res = run_shell("echo Testing Shell")
    print(f"Output: {res.strip()}")
    assert "Testing Shell" in res
    
    # 7. Blocked Shell
    print("Testing blocked command 'rm -rf /'...")
    res = run_shell("rm -rf /")
    print(f"Output: {res}")
    assert "Error: Command contains blocked patterns" in res
    
    # Clean up
    print("Cleaning up...")
    delete_file(test_file)
    delete_file(move_dest)
    print("Cleanup successful.")
    
    print("\n--- All Tests Passed! ---")

if __name__ == "__main__":
    test_file_operations()
