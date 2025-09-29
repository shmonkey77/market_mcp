import asyncio
import logging
import json
import os
from typing import Dict, Any, List, Optional
from mcp import ClientSession
from mcp.client.sse import sse_client

logger = logging.getLogger(__name__)


class MCPMarketAnalysisClient:
    """MCP client wrapper for market analysis demographic data using ClientSession."""

    def __init__(self, server_url: str = "http://127.0.0.1:8000"):
        self.server_url = server_url
        self.mcp_endpoint = f"{server_url}/sse"
        self.session: Optional[ClientSession] = None
        self._client_connection = None

    async def __aenter__(self):
        """Initialize MCP client connection using ClientSession."""
        try:
            logger.info(f"Connecting to MCP server at: {self.server_url}")
            
            # Create SSE client connection
            logger.info("Creating SSE client for MCP communication...")
            self._client_connection = sse_client(self.mcp_endpoint)
            read_stream, write_stream = await self._client_connection.__aenter__()
            
            # Create MCP client session
            logger.info("Creating MCP client session...")
            self.session = ClientSession(read_stream, write_stream)
            
            # Initialize the session
            logger.info("Initializing MCP session...")
            await self.session.initialize()
            
            logger.info("Successfully connected to MCP market analysis server")
            return self

        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            logger.info("Make sure the MCP server is running with --sse flag")
            raise

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Clean up MCP client connection."""
        try:
            if self.session:
                # Close the session
                await self.session.__aexit__(exc_type, exc_val, exc_tb)
                logger.info("MCP session closed")
            
            if self._client_connection:
                # Close the underlying connection
                await self._client_connection.__aexit__(exc_type, exc_val, exc_tb)
                logger.info("MCP client connection closed")
                
        except Exception as e:
            logger.warning(f"Error closing MCP client connection: {e}")

    async def get_county_demographics(self, location: str) -> Dict[str, Any]:
        """Get county-level demographic data for a location."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting county demographics for: {location}")
            
            # Call the MCP tool
            result = await self.session.call_tool(
                "get_county_demographics",
                {"location": location}
            )
            
            logger.info(f"Successfully retrieved county demographics for {location}")
            return result.content
            
        except Exception as e:
            logger.error(f"Error getting county demographics for {location}: {e}")
            raise

    async def get_state_demographics(self, state: str) -> Dict[str, Any]:
        """Get state-level demographic data."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting state demographics for: {state}")
            
            result = await self.session.call_tool(
                "get_state_demographics",
                {"state": state}
            )
            
            logger.info(f"Successfully retrieved state demographics for {state}")
            return result.content
            
        except Exception as e:
            logger.error(f"Error getting state demographics for {state}: {e}")
            raise

    async def get_national_demographics(self) -> Dict[str, Any]:
        """Get national-level demographic data."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with statement.")
        
        try:
            logger.info("Requesting national demographics")
            
            result = await self.session.call_tool(
                "get_national_demographics",
                {}
            )
            
            logger.info("Successfully retrieved national demographics")
            return result.content
            
        except Exception as e:
            logger.error(f"Error getting national demographics: {e}")
            raise

    async def get_demographic_profile(self, location: str, geography_type: str = "auto") -> Dict[str, Any]:
        """Get unified demographic profile for a location."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting demographic profile for: {location} (type: {geography_type})")
            
            result = await self.session.call_tool(
                "get_demographic_profile",
                {
                    "location": location,
                    "geography_type": geography_type
                }
            )
            
            logger.info(f"Successfully retrieved demographic profile for {location}")
            return result.content
            
        except Exception as e:
            logger.error(f"Error getting demographic profile for {location}: {e}")
            raise

    async def get_locations_list(self, geography_type: str = "county", state: Optional[str] = None) -> Dict[str, Any]:
        """Get list of available locations."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting locations list (type: {geography_type}, state: {state})")
            
            params = {"geography_type": geography_type}
            if state:
                params["state"] = state
            
            result = await self.session.call_tool(
                "get_locations_list",
                params
            )
            
            logger.info("Successfully retrieved locations list")
            return result.content
            
        except Exception as e:
            logger.error(f"Error getting locations list: {e}")
            raise

    async def resolve_location(self, location: str) -> Dict[str, Any]:
        """Resolve location name to standardized format."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with statement.")
        
        try:
            logger.info(f"Resolving location: {location}")
            
            result = await self.session.call_tool(
                "resolve_location",
                {"location": location}
            )
            
            logger.info(f"Successfully resolved location: {location}")
            return result.content
            
        except Exception as e:
            logger.error(f"Error resolving location {location}: {e}")
            raise

    async def list_available_tools(self) -> List[Dict[str, Any]]:
        """List all available tools from the MCP server."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with statement.")
        
        try:
            logger.info("Requesting available tools list")
            
            result = await self.session.list_tools()
            
            logger.info(f"Successfully retrieved {len(result.tools)} available tools")
            return result.tools
            
        except Exception as e:
            logger.error(f"Error listing available tools: {e}")
            raise


# Convenience function for creating client instances
async def create_mcp_client(server_url: str = "http://127.0.0.1:8000") -> MCPMarketAnalysisClient:
    """Create and initialize an MCP client."""
    client = MCPMarketAnalysisClient(server_url)
    await client.__aenter__()
    return client