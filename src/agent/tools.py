import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from fastmcp import Client
from fastmcp.exceptions import ToolError

logger = logging.getLogger(__name__)


def serialize_to_dict(obj) -> Dict[str, Any]:
    """
    Robust JSON serializer that converts any object to a dictionary.
    Handles Pydantic models, nested objects, and complex data structures.
    """
    def default_serializer(o):
        # Handle Pydantic models
        if hasattr(o, 'model_dump'):
            try:
                return o.model_dump()
            except Exception:
                pass
        if hasattr(o, 'dict'):
            try:
                return o.dict()
            except Exception:
                pass
        # Handle objects with __dict__
        if hasattr(o, '__dict__'):
            return o.__dict__
        # Handle iterables (but not strings)
        if hasattr(o, '__iter__') and not isinstance(o, (str, bytes)):
            try:
                return list(o)
            except Exception:
                pass
        # Fallback to string representation
        return str(o)
    
    try:
        # Convert to JSON string and back to dict to ensure full serialization
        json_str = json.dumps(obj, default=default_serializer, sort_keys=True)
        return json.loads(json_str)
    except Exception as e:
        logger.warning(f"Serialization failed: {e}")
        return {"error": f"Could not serialize object: {str(e)}", "raw": str(obj)}


class MCPMarketAnalysisClient:
    """FastMCP client wrapper for market analysis demographic data."""

    def __init__(self, server_url: str = "http://127.0.0.1:8000"):
        self.server_url = server_url
        self.mcp_endpoint = f"{server_url}/sse"
        self.client: Optional[Client] = None

    async def __aenter__(self):
        """Initialize FastMCP client connection."""
        try:
            logger.info(f"Connecting to FastMCP server at: {self.server_url}")
            
            # Create FastMCP client - handles all connection details internally
            self.client = Client(self.mcp_endpoint)
            
            # Use standard async with pattern - no manual context management!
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
            
            # FastMCP call_tool - clean and simple
            result = await self.client.call_tool(
                "get_county_demographics",
                {"location": location}
            )
            
            logger.info(f"Successfully retrieved county demographics for {location}")
            return self._extract_result_data(result)
            
        except ToolError as e:
            logger.error(f"Tool error getting county demographics for {location}: {e}")
            raise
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
            return self._extract_result_data(result)
            
        except ToolError as e:
            logger.error(f"Tool error getting state demographics for {state}: {e}")
            raise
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
            return self._extract_result_data(result)
            
        except ToolError as e:
            logger.error(f"Tool error getting national demographics: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting national demographics: {e}")
            raise

    async def get_demographic_profile(self, location: str, geography_type: str = "auto", **kwargs) -> Dict[str, Any]:
        """Get unified demographic profile for a location."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info(f"Requesting demographic profile for: {location} (type: {geography_type})")
            
            params = {
                "location": location,
                "geography_type": geography_type,
                **kwargs
            }
            
            result = await self.client.call_tool(
                "get_demographic_profile",
                params
            )

            logger.info(f"Successfully retrieved demographic profile for {location}")
            logger.debug(f"Result type: {type(result)}")
            extracted = self._extract_result_data(result)
            logger.debug(f"Extracted type: {type(extracted)}")
            return extracted
            
        except ToolError as e:
            logger.error(f"Tool error getting demographic profile for {location}: {e}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"Error getting demographic profile for {location}: {e}", exc_info=True)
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
            return self._extract_result_data(result)
            
        except ToolError as e:
            logger.error(f"Tool error getting locations list: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting locations list: {e}")
            raise

    async def get_employment_statistics(self, location: str, years: int = 5) -> Dict[str, Any]:
        """Get employment statistics from BLS."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")

        try:
            logger.info(f"Requesting employment statistics for: {location}")

            result = await self.client.call_tool(
                "get_employment_statistics",
                {"location": location, "years": years}
            )

            logger.info(f"Successfully retrieved employment statistics for {location}")
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error getting employment statistics for {location}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting employment statistics for {location}: {e}")
            raise

    async def get_unemployment_rate(self, location: str, years: int = 5) -> Dict[str, Any]:
        """Get unemployment rate from BLS."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")

        try:
            logger.info(f"Requesting unemployment rate for: {location}")

            result = await self.client.call_tool(
                "get_unemployment_rate",
                {"location": location, "years": years}
            )

            logger.info(f"Successfully retrieved unemployment rate for {location}")
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error getting unemployment rate for {location}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting unemployment rate for {location}: {e}")
            raise

    async def get_top_industries(self, location: str, year: int = 2021, top_n: int = 10, sort_by: str = "employment") -> Dict[str, Any]:
        """Get top industries from Census CBP."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")

        try:
            logger.info(f"Requesting top {top_n} industries for: {location}")

            result = await self.client.call_tool(
                "get_top_industries",
                {
                    "location": location,
                    "year": year,
                    "top_n": top_n,
                    "sort_by": sort_by
                }
            )

            logger.info(f"Successfully retrieved top industries for {location}")
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error getting top industries for {location}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting top industries for {location}: {e}")
            raise

    async def get_industry_breakdown(self, location: str, year: int = 2021, naics_level: int = 2) -> Dict[str, Any]:
        """Get industry breakdown from Census CBP."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")

        try:
            logger.info(f"Requesting industry breakdown for: {location}")

            result = await self.client.call_tool(
                "get_industry_breakdown",
                {
                    "location": location,
                    "year": year,
                    "naics_level": naics_level
                }
            )

            logger.info(f"Successfully retrieved industry breakdown for {location}")
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error getting industry breakdown for {location}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting industry breakdown for {location}: {e}")
            raise

    async def get_business_patterns(self, location: str, year: int = 2021, naics_code: str = None) -> Dict[str, Any]:
        """Get business patterns from Census CBP."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")

        try:
            logger.info(f"Requesting business patterns for: {location}")

            params = {"location": location, "year": year}
            if naics_code:
                params["naics_code"] = naics_code

            result = await self.client.call_tool(
                "get_business_patterns",
                params
            )

            logger.info(f"Successfully retrieved business patterns for {location}")
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error getting business patterns for {location}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting business patterns for {location}: {e}")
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
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error resolving location {location}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error resolving location {location}: {e}")
            raise

    async def search_datagov(self, query: str, location: str = None, max_results: int = 10) -> Dict[str, Any]:
        """
        Search data.gov catalog for datasets.

        Args:
            query: Search query (e.g., "agriculture", "federal contracts")
            location: Optional location filter (e.g., "Fresno County", "California")
            max_results: Maximum number of results (default: 10, max: 100)

        Returns:
            Search results with datasets, total count, and summary
        """
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")

        try:
            logger.info(f"Searching data.gov for: {query} (location: {location})")

            params = {"query": query, "max_results": max_results}
            if location:
                params["location"] = location

            result = await self.client.call_tool(
                "search_datagov",
                params
            )

            logger.info(f"Successfully searched data.gov for {query}")
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error searching data.gov for {query}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error searching data.gov for {query}: {e}")
            raise

    async def get_dataset_details(self, dataset_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific data.gov dataset.

        Args:
            dataset_id: Dataset identifier from search results

        Returns:
            Detailed dataset metadata
        """
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")

        try:
            logger.info(f"Getting dataset details for: {dataset_id}")

            result = await self.client.call_tool(
                "get_dataset_details",
                {"dataset_id": dataset_id}
            )

            logger.info(f"Successfully retrieved dataset details for {dataset_id}")
            return self._extract_result_data(result)

        except ToolError as e:
            logger.error(f"Tool error getting dataset details for {dataset_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting dataset details for {dataset_id}: {e}")
            raise

    async def list_available_tools(self) -> List[Dict[str, Any]]:
        """List all available tools from the MCP server."""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async with statement.")
        
        try:
            logger.info("Requesting available tools list")
            
            # FastMCP provides list_tools method
            tools = await self.client.list_tools()
            
            logger.info(f"Successfully retrieved {len(tools)} available tools")
            return tools
            
        except Exception as e:
            logger.error(f"Error listing available tools: {e}")
            raise

    def _extract_result_data(self, result) -> Dict[str, Any]:
        """Extract data from FastMCP result object using robust serialization."""
        logger.debug(f"Extracting result data from type: {type(result)}")
        return serialize_to_dict(result)


# Convenience function for creating client instances
async def create_mcp_client(server_url: str = "http://127.0.0.1:8000") -> MCPMarketAnalysisClient:
    """Create and initialize a FastMCP client."""
    client = MCPMarketAnalysisClient(server_url)
    await client.__aenter__()
    return client