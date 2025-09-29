import asyncio
import logging
import json
import os
from typing import Dict, Any, List, Optional
from langchain_mcp_adapters.client import SSEConnection
from fastmcp.client import Client, SSETransport

logger = logging.getLogger(__name__)


class MCPMarketAnalysisClient:
    """FastMCP client wrapper for market analysis demographic data."""

    def __init__(self, server_url: str = "http://127.0.0.1:8000"):
        self.server_url = server_url
        self.mcp_endpoint = f"{server_url}/mcp/sse"
        self.client: Optional[Client] = None
        self.connection = None

    async def __aenter__(self):
        """Initialize FastMCP client connection."""
        try:
            logger.info(f"Connecting to FastMCP server at: {self.server_url}")
            
            # Create SSE connection using langchain-mcp-adapters
            self.connection = SSEConnection(self.mcp_endpoint)
            
            # Create FastMCP client
            self.client = Client(self.connection)
            
            # Initialize the connection
            await self.client.__aenter__()
            
            logger.info("Successfully connected to FastMCP market analysis server")
            return self

        except Exception as e:
            logger.error(f"Failed to connect to FastMCP server: {e}")
            logger.info("Make sure the MCP server is running with --sse flag")
            raise

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Clean up FastMCP client connection."""
        try:
            if self.client:
                await self.client.__aexit__(exc_type, exc_val, exc_tb)
                logger.info("FastMCP client connection closed")
        except Exception as e:
            logger.warning(f"Error closing FastMCP client connection: {e}")

    async def get_county_demographics(self, location: str) -> Dict[str, Any]:
        """Get county-level demographic data for a location."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting county demographics for: {location}")
            
            # Call the MCP tool
            result = await self.client.call_tool(
                "get_county_demographics",
                {"location": location}
            )
            
            logger.info(f"Successfully retrieved county demographics for {location}")
            return result
            
        except Exception as e:
            logger.error(f"Error getting county demographics for {location}: {e}")
            raise

    async def get_state_demographics(self, state: str) -> Dict[str, Any]:
        """Get state-level demographic data."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting state demographics for: {state}")
            
            result = await self.client.call_tool(
                "get_state_demographics",
                {"state": state}
            )
            
            logger.info(f"Successfully retrieved state demographics for {state}")
            return result
            
        except Exception as e:
            logger.error(f"Error getting state demographics for {state}: {e}")
            raise

    async def get_national_demographics(self) -> Dict[str, Any]:
        """Get national-level demographic data."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info("Requesting national demographics")
            
            result = await self.client.call_tool(
                "get_national_demographics",
                {}
            )
            
            logger.info("Successfully retrieved national demographics")
            return result
            
        except Exception as e:
            logger.error(f"Error getting national demographics: {e}")
            raise

    async def get_demographic_profile(self, location: str, geography_type: str = "auto") -> Dict[str, Any]:
        """Get unified demographic profile for a location."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting demographic profile for: {location} (type: {geography_type})")
            
            result = await self.client.call_tool(
                "get_demographic_profile",
                {
                    "location": location,
                    "geography_type": geography_type
                }
            )
            
            logger.info(f"Successfully retrieved demographic profile for {location}")
            return result
            
        except Exception as e:
            logger.error(f"Error getting demographic profile for {location}: {e}")
            raise

    async def get_locations_list(self, geography_type: str = "county", state: Optional[str] = None) -> Dict[str, Any]:
        """Get list of available locations."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting locations list (type: {geography_type}, state: {state})")
            
            params = {"geography_type": geography_type}
            if state:
                params["state"] = state
            
            result = await self.client.call_tool(
                "get_locations_list",
                params
            )
            
            logger.info("Successfully retrieved locations list")
            return result
            
        except Exception as e:
            logger.error(f"Error getting locations list: {e}")
            raise

    async def resolve_location(self, location: str) -> Dict[str, Any]:
        """Resolve location name to standardized format."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info(f"Resolving location: {location}")
            
            result = await self.client.call_tool(
                "resolve_location",
                {"location": location}
            )
            
            logger.info(f"Successfully resolved location: {location}")
            return result
            
        except Exception as e:
            logger.error(f"Error resolving location {location}: {e}")
            raise

    async def list_available_tools(self) -> List[Dict[str, Any]]:
        """List all available tools from the MCP server."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info("Requesting available tools list")
            
            tools = await self.client.list_tools()
            
            logger.info(f"Successfully retrieved {len(tools)} available tools")
            return tools
            
        except Exception as e:
            logger.error(f"Error listing available tools: {e}")
            raise


# Convenience function for creating client instances
async def create_mcp_client(server_url: str = "http://127.0.0.1:8000") -> MCPMarketAnalysisClient:
    """Create and initialize an MCP client."""
    client = MCPMarketAnalysisClient(server_url)
    await client.__aenter__()
    return client