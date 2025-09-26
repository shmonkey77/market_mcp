#!/usr/bin/env python3
"""
Start both MCP Server and Agent together.
"""

import asyncio
import subprocess
import sys
import os
import signal
import logging
import time
from typing import Optional

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ServerAgentLauncher:
    """Manages launching and coordinating MCP server and agent."""
    
    def __init__(self):
        self.server_process: Optional[subprocess.Popen] = None
        self.agent_ready = False
        self.shutdown_requested = False
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}, shutting down...")
        self.shutdown_requested = True
        self.cleanup()
        sys.exit(0)
    
    def cleanup(self):
        """Clean up processes."""
        if self.server_process:
            logger.info("Stopping MCP server...")
            self.server_process.terminate()
            try:
                self.server_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning("MCP server didn't stop gracefully, killing...")
                self.server_process.kill()
            self.server_process = None
    
    def start_mcp_server(self) -> bool:
        """Start the MCP server."""
        try:
            logger.info("Starting MCP server...")
            
            # Change to market_analysis directory
            server_dir = os.path.join(os.path.dirname(__file__), 'market_analysis')
            
            # Start the server process
            self.server_process = subprocess.Popen(
                [sys.executable, 'main.py'],
                cwd=server_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Give server time to start
            time.sleep(3)
            
            # Check if server is still running
            if self.server_process.poll() is None:
                logger.info("✅ MCP server started successfully")
                return True
            else:
                stdout, stderr = self.server_process.communicate()
                logger.error(f"❌ MCP server failed to start:")
                logger.error(f"STDOUT: {stdout}")
                logger.error(f"STDERR: {stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error starting MCP server: {e}")
            return False
    
    def check_server_health(self) -> bool:
        """Check if MCP server is healthy."""
        if not self.server_process:
            return False
        
        return self.server_process.poll() is None
    
    async def run_agent_interactive(self):
        """Run agent in interactive mode."""
        try:
            logger.info("Starting agent in interactive mode...")
            
            # Import and run agent
            from src.agent import MarketAnalysisAgent
            
            agent = MarketAnalysisAgent(use_mock_tools=False)  # Use real MCP server
            
            print("\n" + "="*60)
            print("🚀 MARKET ANALYSIS SYSTEM READY")
            print("="*60)
            print("MCP Server: ✅ Running")
            print("Agent: ✅ Ready")
            print("Type your market analysis queries below.")
            print("Commands: 'quit', 'exit', 'status', 'help'")
            print("="*60)
            
            try:
                while not self.shutdown_requested:
                    try:
                        query = input("\n📝 Market Analysis Query: ").strip()
                        
                        if not query:
                            continue
                        
                        if query.lower() in ['quit', 'exit', 'q']:
                            print("Shutting down system... 👋")
                            break
                        
                        if query.lower() == 'status':
                            server_status = "✅ Running" if self.check_server_health() else "❌ Stopped"
                            print(f"\n📊 System Status:")
                            print(f"  MCP Server: {server_status}")
                            print(f"  Agent: ✅ Ready")
                            continue
                        
                        if query.lower() == 'help':
                            print("\n📚 Help:")
                            print("  • Enter demographic analysis queries")
                            print("  • Examples:")
                            print("    - 'Analyze Travis County, Texas for retail expansion'")
                            print("    - 'Compare California and Texas demographics'")
                            print("    - 'National age distribution analysis'")
                            print("  • Commands: quit, exit, status, help")
                            continue
                        
                        # Check server health before processing
                        if not self.check_server_health():
                            print("❌ MCP server is not running. Please restart the system.")
                            continue
                        
                        print(f"\n🔄 Analyzing: {query}")
                        print("-" * 50)
                        
                        results = await agent.analyze_market(query)
                        
                        if results['success']:
                            print("✅ Analysis Complete")
                            if results['locations_analyzed']:
                                print(f"📍 Locations: {', '.join(results['locations_analyzed'])}")
                            
                            print(f"\n📊 ANALYSIS REPORT:")
                            print("-" * 50)
                            print(results['report'])
                            print("-" * 50)
                        else:
                            print("❌ Analysis Failed:")
                            for error in results['errors']:
                                print(f"  • {error}")
                    
                    except KeyboardInterrupt:
                        print("\n\nShutting down...")
                        break
                    except Exception as e:
                        logger.error(f"Error processing query: {e}")
                        print(f"❌ Error: {str(e)}")
                        
            finally:
                await agent.close()
                
        except Exception as e:
            logger.error(f"Error in agent interactive mode: {e}")
            print(f"❌ Agent error: {str(e)}")
    
    async def run_system(self):
        """Run the complete system."""
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        try:
            # Start MCP server
            if not self.start_mcp_server():
                logger.error("Failed to start MCP server")
                return False
            
            # Wait a bit more for server to fully initialize
            logger.info("Waiting for MCP server to fully initialize...")
            time.sleep(5)
            
            # Run agent interactive mode
            await self.run_agent_interactive()
            
        except Exception as e:
            logger.error(f"System error: {e}")
            return False
        finally:
            self.cleanup()
        
        return True

def main():
    """Main entry point."""
    print("🚀 Market Analysis System Launcher")
    print("Starting MCP Server and Agent...")
    
    launcher = ServerAgentLauncher()
    
    try:
        success = asyncio.run(launcher.run_system())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nShutdown requested by user")
        launcher.cleanup()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        launcher.cleanup()
        sys.exit(1)

if __name__ == "__main__":
    main()
