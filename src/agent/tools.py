"""
Tools for the Market Analysis Agent to interact with the MCP server.
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
import httpx

logger = logging.getLogger(__name__)

class MCPTools:
    """Tools for interacting with the Market Analysis MCP server."""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000"):
        """
        Initialize MCP tools.
        
        Args:
            mcp_server_url: URL of the MCP server
        """
        self.mcp_server_url = mcp_server_url
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def get_county_demographics(self, location: str) -> Dict[str, Any]:
        """
        Get demographic data for a county.
        
        Args:
            location: County name or FIPS code
            
        Returns:
            Demographic data dictionary
        """
        try:
            # For now, we'll import and use the MCP server directly
            # In production, this would make HTTP calls to the MCP server
            import sys
            import os
            sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'market_analysis'))
            
            from main import ensure_services_initialized, demographic_service, get_county_demographics
            
            await ensure_services_initialized()
            result = await get_county_demographics(location)
            logger.info(f"Retrieved county demographics for: {location}")
            return result
            
        except Exception as e:
            logger.error(f"Error getting county demographics for {location}: {e}")
            return {"error": str(e)}
    
    async def get_state_demographics(self, state: str) -> Dict[str, Any]:
        """
        Get demographic data for a state.
        
        Args:
            state: State name or FIPS code
            
        Returns:
            Demographic data dictionary
        """
        try:
            import sys
            import os
            sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'market_analysis'))
            
            from main import ensure_services_initialized, demographic_service, get_state_demographics
            
            await ensure_services_initialized()
            result = await get_state_demographics(state)
            logger.info(f"Retrieved state demographics for: {state}")
            return result
            
        except Exception as e:
            logger.error(f"Error getting state demographics for {state}: {e}")
            return {"error": str(e)}
    
    async def get_national_demographics(self) -> Dict[str, Any]:
        """
        Get demographic data for the nation.
        
        Returns:
            National demographic data dictionary
        """
        try:
            import sys
            import os
            sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'market_analysis'))
            
            from main import ensure_services_initialized, demographic_service, get_national_demographics
            
            await ensure_services_initialized()
            result = await get_national_demographics()
            logger.info("Retrieved national demographics")
            return result
            
        except Exception as e:
            logger.error(f"Error getting national demographics: {e}")
            return {"error": str(e)}
    
    async def gather_location_data(self, locations: List[str]) -> Dict[str, Any]:
        """
        Gather demographic data for multiple locations.
        
        Args:
            locations: List of location names/codes
            
        Returns:
            Dictionary mapping locations to their demographic data
        """
        results = {}
        
        for location in locations:
            try:
                # Determine if it's a county, state, or national query
                if location.lower() in ['us', 'usa', 'united states', 'national']:
                    data = await self.get_national_demographics()
                    results[location] = data
                elif ',' in location and 'county' in location.lower():
                    # Likely a county
                    data = await self.get_county_demographics(location)
                    results[location] = data
                else:
                    # Assume it's a state
                    data = await self.get_state_demographics(location)
                    results[location] = data
                    
            except Exception as e:
                logger.error(f"Error gathering data for {location}: {e}")
                results[location] = {"error": str(e)}
        
        return results
    
    async def close(self):
        """Close the HTTP client."""
        try:
            await self.client.aclose()
        except Exception as e:
            logger.error(f"Error closing HTTP client: {e}")

class MockMCPTools(MCPTools):
    """Mock version of MCP tools for testing."""
    
    def __init__(self):
        """Initialize mock tools without HTTP client."""
        self.mcp_server_url = "mock://localhost"
    
    async def get_county_demographics(self, location: str) -> Dict[str, Any]:
        """Mock county demographics data."""
        return {
            "fips": "48453",
            "name": f"Mock data for {location}",
            "geography_level": "county",
            "population": {
                "total": {"acs_5yr": 1290188, "acs_1yr": 1318814}
            },
            "age": {
                "under_18": {"acs_5yr": 245000, "acs_1yr": 250000},
                "18_to_64": {"acs_5yr": 900000, "acs_1yr": 920000},
                "65_and_over": {"acs_5yr": 145000, "acs_1yr": 148000}
            },
            "income": {
                "median_household": {"acs_5yr": 78000, "acs_1yr": 82000}
            }
        }
    
    async def get_state_demographics(self, state: str) -> Dict[str, Any]:
        """Mock state demographics data."""
        return {
            "fips": "48",
            "name": f"Mock data for {state}",
            "geography_level": "state",
            "population": {
                "total": {"acs_5yr": 30000000, "acs_1yr": 30500000}
            },
            "age": {
                "under_18": {"acs_5yr": 7500000, "acs_1yr": 7600000},
                "18_to_64": {"acs_5yr": 19000000, "acs_1yr": 19200000},
                "65_and_over": {"acs_5yr": 3500000, "acs_1yr": 3700000}
            },
            "income": {
                "median_household": {"acs_5yr": 65000, "acs_1yr": 68000}
            }
        }
    
    async def get_national_demographics(self) -> Dict[str, Any]:
        """Mock national demographics data."""
        return {
            "fips": "US",
            "name": "United States",
            "geography_level": "national",
            "population": {
                "total": {"acs_5yr": 333000000, "acs_1yr": 335000000}
            },
            "age": {
                "under_18": {"acs_5yr": 73000000, "acs_1yr": 74000000},
                "18_to_64": {"acs_5yr": 206000000, "acs_1yr": 208000000},
                "65_and_over": {"acs_5yr": 54000000, "acs_1yr": 56000000}
            },
            "income": {
                "median_household": {"acs_5yr": 70000, "acs_1yr": 72000}
            }
        }
    
    async def close(self):
        """Mock close method."""
        pass
