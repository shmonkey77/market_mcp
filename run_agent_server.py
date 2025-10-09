#!/usr/bin/env python3

import os
import sys
import time
import signal
import subprocess
import requests
from pathlib import Path

# Import centralized logging
from logging_config import setup_logging, log_server_startup, log_server_ready

# Set up logging for the launcher
logger = setup_logging(level="INFO", component="launcher")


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
    logger.info("Starting Market Analysis System")
    logger.info("=" * 60)

    processes = []

    try:
        # Check if MCP server port is available
        if check_port(8000):
            logger.warning("Port 8000 is already in use (MCP server may already be running)")
            response = input("Continue anyway? (y/n): ").strip().lower()
            if response != 'y':
                sys.exit(0)
        else:
            # Start MCP server
            logger.info("Starting MCP Server on port 8000...")
            mcp_process = subprocess.Popen(
                ["uv", "run", "python", "market_analysis/main.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            processes.append(("MCP Server", mcp_process))

            # Wait for MCP server
            logger.info("   Waiting for MCP server to start...")
            if wait_for_server("http://localhost:8000", timeout=30):
                logger.info("   ✅ MCP Server is ready")
            else:
                logger.error("   ❌ MCP Server failed to start")
                sys.exit(1)

        # Check if Agent API port is available
        if check_port(8001):
            logger.error("⚠️  Port 8001 is already in use")
            sys.exit(1)

        # Start Agent API server
        logger.info("2️⃣  Starting Agent API Server on port 8001...")
        agent_process = subprocess.Popen(
            ["uv", "run", "python", "agent_api.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        processes.append(("Agent API", agent_process))

        # Wait for Agent API
        logger.info("   Waiting for Agent API to start...")
        if wait_for_server("http://localhost:8001/health", timeout=60):
            logger.info("   ✅ Agent API is ready")
        else:
            logger.error("   ❌ Agent API failed to start")
            # Print error logs
            if agent_process.poll() is not None:
                output, _ = agent_process.communicate()
                logger.error(f"   Error output: {output}")
            sys.exit(1)

        logger.info("=" * 60)
        logger.info("System is ready!")
        logger.info("=" * 60)
        logger.info("Servers:")
        logger.info(f"   MCP Server:   http://localhost:8000")
        logger.info(f"   Agent API:    http://localhost:8001")
        logger.info(f"   API Docs:     http://localhost:8001/docs")
        logger.info("Usage:")
        logger.info("Press Ctrl+C to stop both servers")
        logger.info("=" * 60)

        # Keep running and showing logs
        while True:
            time.sleep(1)
            # Check if processes are still running
            for name, process in processes:
                if process.poll() is not None:
                    logger.error(f"⚠️  {name} stopped unexpectedly (exit code: {process.returncode})")
                    sys.exit(1)

    except KeyboardInterrupt:
        logger.info("🛑 Shutting down servers...")

    finally:
        # Clean up processes
        for name, process in processes:
            try:
                logger.info(f"   Stopping {name}...")
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning(f"   Force killing {name}...")
                process.kill()
            except Exception as e:
                logger.error(f"   Error stopping {name}: {e}")

        # Ensure ports are freed
        logger.info("🧹 Cleaning up ports...")
        kill_process_on_port(8000)
        kill_process_on_port(8001)

        logger.info("✅ Shutdown complete")


if __name__ == "__main__":
    main()
