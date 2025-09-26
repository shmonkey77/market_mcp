#!/usr/bin/env python3
"""Debug script to test MCP server startup."""

import asyncio
import subprocess
import sys

async def test_server_startup():
    """Test if the server starts and responds."""
    try:
        # Start the server as a subprocess
        process = subprocess.Popen(
            ["uv", "run", "python", "debug_simple_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # Wait a bit for startup
        await asyncio.sleep(3)

        # Check if process is still running
        if process.poll() is None:
            print("✅ Server process is running")
            # Try to get some output
            try:
                stdout, stderr = process.communicate(timeout=5)
                if stdout:
                    print(f"STDOUT: {stdout}")
                if stderr:
                    print(f"STDERR: {stderr}")
            except subprocess.TimeoutExpired:
                print("Server is running but not producing output (normal for MCP servers)")
                process.terminate()
                stdout, stderr = process.communicate()
                if stdout:
                    print(f"STDOUT: {stdout}")
                if stderr:
                    print(f"STDERR: {stderr}")
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Server process exited with code: {process.returncode}")
            if stdout:
                print(f"STDOUT: {stdout}")
            if stderr:
                print(f"STDERR: {stderr}")

    except Exception as e:
        print(f"❌ Error testing server: {e}")

if __name__ == "__main__":
    asyncio.run(test_server_startup())