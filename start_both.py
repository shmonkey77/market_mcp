#!/usr/bin/env python3
"""
Start both MCP Server and Agent together.

This script provides a convenient way to start the MCP server in the background
and then run the agent CLI, or run them separately for development.
"""

import asyncio
import subprocess
import sys
import time
import os
import signal
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ServerManager:
    """Manages the MCP server process."""
    
    def __init__(self):
        self.server_process = None
        self.project_root = Path(__file__).parent
    
    def start_server(self):
        """Start the HTTPS MCP server in the background."""
        print("🚀 Starting HTTPS MCP server on port 8000...")

        try:
            # Start the server process using the HTTPS version
            self.server_process = subprocess.Popen(
                ["uv", "run", "--directory", "market_analysis", "python", "main.py"],
                cwd=self.project_root,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=dict(os.environ, PYTHONPATH=str(self.project_root))
            )

            # Give the server more time to start (HTTPS takes longer)
            time.sleep(5)

            # Check if the process is still running
            if self.server_process.poll() is None:
                print("✅ HTTPS MCP server started successfully on https://localhost:8000")
                return True
            else:
                stdout, stderr = self.server_process.communicate()
                print(f"❌ HTTPS MCP server failed to start")
                print(f"STDOUT: {stdout.decode()}")
                print(f"STDERR: {stderr.decode()}")
                return False

        except Exception as e:
            print(f"❌ Failed to start HTTPS MCP server: {e}")
            return False
    
    def stop_server(self):
        """Stop the HTTPS MCP server."""
        if self.server_process and self.server_process.poll() is None:
            print("🛑 Stopping HTTPS MCP server...")
            self.server_process.terminate()
            try:
                self.server_process.wait(timeout=5)
                print("✅ HTTPS MCP server stopped")
            except subprocess.TimeoutExpired:
                print("⚠️ Server didn't stop gracefully, force killing...")
                self.server_process.kill()
                self.server_process.wait()
                print("✅ HTTPS MCP server force stopped")
    
    def __enter__(self):
        """Context manager entry."""
        if self.start_server():
            return self
        else:
            raise RuntimeError("Failed to start MCP server")
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop_server()


async def run_agent_cli(query=None):
    """Run the agent CLI."""
    print("🤖 Starting Market Analysis Agent...")
    
    try:
        from src.agent import create_market_agent
        
        # Create the agent
        agent = await create_market_agent()
        
        if query:
            # Run with provided query
            print(f"📊 Analyzing: {query}")
            print("-" * 60)
            result = await agent.analyze_market(query)
            
            if result["success"]:
                print("✅ Analysis completed successfully!")
                print(f"📍 Locations: {', '.join(result['locations_analyzed'])}")
                print(f"📈 Data types: {', '.join(result['data_types'])}")
                print("\n📄 REPORT:")
                print(result["report"])
            else:
                print("❌ Analysis failed!")
                print(f"Error: {result['error']}")
        else:
            # Interactive mode
            print("=" * 40)
            while True:
                query = input("Enter your market analysis query (or 'quit' to exit): ").strip()
                
                if not query or query.lower() == 'quit':
                    break
                
                print(f"\n📊 Analyzing: {query}")
                print("-" * 60)
                
                result = await agent.analyze_market(query)
                
                if result["success"]:
                    print("✅ Analysis completed successfully!")
                    print(f"📍 Locations: {', '.join(result['locations_analyzed'])}")
                    print(f"📈 Data types: {', '.join(result['data_types'])}")
                    print("\n📄 REPORT:")
                    print(result["report"])
                else:
                    print("❌ Analysis failed!")
                    print(f"Error: {result['error']}")
                
                print("\n" + "=" * 40)
                
    except Exception as e:
        print(f"❌ Agent error: {e}")


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "server":
            # Start only the server
            print("🚀 Starting HTTPS MCP server only...")
            server_manager = ServerManager()
            try:
                with server_manager:
                    print("Server running at https://localhost:8000")
                    print("Press Ctrl+C to stop the server")
                    while True:
                        time.sleep(1)
            except KeyboardInterrupt:
                print("\n👋 Shutting down...")
                
        elif command == "agent":
            # Start only the agent (will start its own server instance)
            query = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else None
            asyncio.run(run_agent_cli(query))
            
        elif command == "help":
            print_help()
            
        else:
            print(f"❌ Unknown command: {command}")
            print_help()
    else:
        # Start agent only (it will manage its own server instance)
        print("🔄 Starting Market Analysis Agent...")
        print("ℹ️  Note: Each agent instance starts its own MCP server for optimal performance")

        def signal_handler(signum, frame):
            print("\n👋 Shutting down...")
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)

        try:
            # Run the agent directly - it will start its own server
            asyncio.run(run_agent_cli())
        except KeyboardInterrupt:
            print("\n👋 Shutting down...")
        except Exception as e:
            print(f"❌ Error: {e}")


def print_help():
    """Print help information."""
    print("""
🔍 Market Analysis System (HTTPS MCP)

Usage:
  python start_both.py                    # Start Market Analysis Agent (connects to HTTPS MCP server)
  python start_both.py server             # Start standalone HTTPS MCP server on port 8000
  python start_both.py agent [query]      # Start agent with optional query (connects to HTTPS server)
  python start_both.py help               # Show this help

Examples:
  python start_both.py
  python start_both.py server
  python start_both.py agent "Analyze demographics for Austin, Texas"

Environment Variables:
  OPENAI_API_KEY                          # Required for agent
  CENSUS_API_KEY                          # Optional for MCP server (rate limits apply without it)

Network:
  HTTPS MCP Server runs on: https://localhost:8000
  Uses self-signed certificates for development

Note: The agent connects to the HTTPS MCP server via streamable HTTP protocol on port 8000.
""")


if __name__ == "__main__":
    main()
