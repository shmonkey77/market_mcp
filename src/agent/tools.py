import asyncio
import logging
import json
import os
import ssl
from typing import Dict, Any, List, Optional
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
import httpx

logger = logging.getLogger(__name__)


class MCPMarketAnalysisClient:
    """MCP client wrapper for market analysis demographic data via HTTPS."""

    def __init__(self, server_url: str = "https://localhost:8000"):
        self.server_url = server_url
        self.mcp_endpoint = f"{server_url}/mcp/sse"
        self.session: Optional[ClientSession] = None
        self._client_connection = None
        self.http_client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self):
        """Initialize HTTPS MCP client connection."""
        try:
            logger.info(f"Connecting to MCP server at: {self.server_url}")

            logger.info("Creating StreamableHTTP client for MCP communication...")
            # Use streamablehttp_client as an async context manager
            self._client_connection = streamablehttp_client(self.mcp_endpoint)
            read_stream, write_stream, get_session_id = await self._client_connection.__aenter__()

            logger.info("Creating MCP client session...")
            # Create session with the streams
            self.session = ClientSession(read_stream, write_stream)

            logger.info("Initializing MCP session...")
            await self.session.initialize()

            logger.info("Successfully connected to HTTPS MCP market analysis server")
            return self

        except Exception as e:
            logger.error(f"Failed to connect to HTTPS MCP server: {e}")
            logger.error(f"Error type: {type(e).__name__}")
            if hasattr(e, '__traceback__'):
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")

            # Clean up on failure
            if self._client_connection:
                try:
                    await self._client_connection.__aexit__(None, None, None)
                except Exception:
                    pass
            raise

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Close HTTPS MCP client connection."""
        if self.session:
            try:
                # ClientSession doesn't have a close method, just clear the reference
                self.session = None
            except Exception as e:
                logger.warning(f"Error closing MCP session: {e}")

        if self._client_connection:
            try:
                await self._client_connection.__aexit__(exc_type, exc_val, exc_tb)
            except Exception as e:
                logger.warning(f"Error closing client connection: {e}")

    async def get_demographic_profile(
        self,
        location: str,
        geography_level: str = "county",
        include_income: bool = True,
        include_race: bool = True,
        include_age: bool = True,
        include_gender: bool = True
    ) -> Dict[str, Any]:
        """
        Get demographic profile for a location.

        Args:
            location: Location name (e.g., "San Francisco County, CA")
            geography_level: Level of geography ("county", "state", "national")
            include_income: Include median income data
            include_race: Include racial demographics
            include_age: Include age distribution
            include_gender: Include gender distribution

        Returns:
            Dictionary containing demographic profile data
        """
        if not self.session:
            raise RuntimeError("MCP client not initialized")

        try:
            result = await self.session.call_tool(
                "get_demographic_profile",
                {
                    "location": location,
                    "geography_type": geography_level
                }
            )

            if result.isError:
                logger.error(f"MCP tool error: {result.content}")
                return {"error": result.content}

            return json.loads(result.content[0].text) if result.content else {}

        except Exception as e:
            logger.error(f"Error calling demographic profile tool: {e}")
            return {"error": str(e)}

    async def get_locations_list(
        self,
        geography_level: str = "county",
        state: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get available locations list.

        Args:
            geography_level: Level of geography ("county", "state", "national")
            state: State filter for counties (optional)

        Returns:
            Dictionary containing available locations
        """
        if not self.session:
            raise RuntimeError("MCP client not initialized")

        try:
            args = {"geography_type": geography_level}
            if state:
                args["state"] = state

            result = await self.session.call_tool("get_locations_list", args)

            if result.isError:
                logger.error(f"MCP tool error: {result.content}")
                return {"error": result.content}

            return json.loads(result.content[0].text) if result.content else {}

        except Exception as e:
            logger.error(f"Error calling locations list tool: {e}")
            return {"error": str(e)}

    async def resolve_location(self, location_query: str) -> Dict[str, Any]:
        """
        Resolve a location query to standardized format.

        Args:
            location_query: Natural language location query

        Returns:
            Dictionary containing resolved location information
        """
        if not self.session:
            raise RuntimeError("MCP client not initialized")

        try:
            result = await self.session.call_tool(
                "resolve_location",
                {"location": location_query}
            )

            if result.isError:
                logger.error(f"MCP tool error: {result.content}")
                return {"error": result.content}

            return json.loads(result.content[0].text) if result.content else {}

        except Exception as e:
            logger.error(f"Error calling resolve location tool: {e}")
            return {"error": str(e)}
