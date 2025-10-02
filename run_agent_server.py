#!/usr/bin/env python3
"""
Unified script to start both the MCP server and the Agent API server.
"""

import os
import sys
import time
import signal
import subprocess
import requests
from pathlib import Path


def check_port(port: int) -> bool:
    """Check if a port is already in use."""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0


def kill_process_on_port(port: int) -> None:
    """Kill any process using the specified port."""
    try:
        # Use lsof to find process on port
        result = subprocess.run(
            ['lsof', '-ti', f':{port}'],
            capture_output=True,
            text=True
        )

        if result.returncode == 0 and result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                try:
                    print(f"   Killing process {pid} on port {port}")
                    os.kill(int(pid), signal.SIGTERM)
                    time.sleep(0.5)
                    # Force kill if still alive
                    try:
                        os.kill(int(pid), signal.SIGKILL)
                    except ProcessLookupError:
                        pass  # Already dead
                except (ValueError, ProcessLookupError) as e:
                    print(f"   Could not kill PID {pid}: {e}")
    except Exception as e:
        print(f"   Error killing process on port {port}: {e}")


def wait_for_server(url: str, timeout: int = 30) -> bool:
    """Wait for a server to be ready."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            response = requests.get(url, timeout=1)
            if response.status_code in [200, 404]:  # 404 is ok for root
                return True
        except:
            pass
        time.sleep(0.5)
    return False


def main():
    """Start both servers."""
    print("🚀 Starting Market Analysis System")
    print("=" * 60)

    processes = []

    try:
        # Check if MCP server port is available
        if check_port(8000):
            print("⚠️  Port 8000 is already in use (MCP server may already be running)")
            response = input("Continue anyway? (y/n): ").strip().lower()
            if response != 'y':
                sys.exit(0)
        else:
            # Start MCP server
            print("\n1️⃣  Starting MCP Server on port 8000...")
            mcp_process = subprocess.Popen(
                ["uv", "run", "python", "market_analysis/main.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            processes.append(("MCP Server", mcp_process))

            # Wait for MCP server
            print("   Waiting for MCP server to start...")
            if wait_for_server("http://localhost:8000", timeout=30):
                print("   ✅ MCP Server is ready")
            else:
                print("   ❌ MCP Server failed to start")
                sys.exit(1)

        # Check if Agent API port is available
        if check_port(8001):
            print("⚠️  Port 8001 is already in use")
            sys.exit(1)

        # Start Agent API server
        print("\n2️⃣  Starting Agent API Server on port 8001...")
        agent_process = subprocess.Popen(
            ["uv", "run", "python", "agent_api.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        processes.append(("Agent API", agent_process))

        # Wait for Agent API
        print("   Waiting for Agent API to start...")
        if wait_for_server("http://localhost:8001/health", timeout=60):
            print("   ✅ Agent API is ready")
        else:
            print("   ❌ Agent API failed to start")
            # Print error logs
            if agent_process.poll() is not None:
                output, _ = agent_process.communicate()
                print(f"   Error output: {output}")
            sys.exit(1)

        print("\n" + "=" * 60)
        print("✅ System is ready!")
        print("=" * 60)
        print("\n📡 Servers:")
        print(f"   MCP Server:   http://localhost:8000")
        print(f"   Agent API:    http://localhost:8001")
        print(f"   API Docs:     http://localhost:8001/docs")
        print("\n💡 Usage:")
        print("   python agent_client.py \"your query here\"")
        print("   python agent_client.py --interactive")
        print("   python agent_client.py --help")
        print("\n⌨️  Press Ctrl+C to stop both servers")
        print("=" * 60)

        # Keep running and showing logs
        while True:
            time.sleep(1)
            # Check if processes are still running
            for name, process in processes:
                if process.poll() is not None:
                    print(f"\n⚠️  {name} stopped unexpectedly (exit code: {process.returncode})")
                    sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")

    finally:
        # Clean up processes
        for name, process in processes:
            try:
                print(f"   Stopping {name}...")
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print(f"   Force killing {name}...")
                process.kill()
            except Exception as e:
                print(f"   Error stopping {name}: {e}")

        # Ensure ports are freed
        print("\n🧹 Cleaning up ports...")
        kill_process_on_port(8000)
        kill_process_on_port(8001)

        print("✅ Shutdown complete")


if __name__ == "__main__":
    main()
