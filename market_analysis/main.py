"""
Market Analysis MCP Server - Refactored Entry Point

A comprehensive MCP server for demographic and market analysis using Census ACS data.
Provides county, state, and national level demographic data including population,
age distribution, gender, race, ethnicity, and income statistics.

Uses both ACS 1-year (2023) and 5-year (2019-2023) estimates for comprehensive coverage.
"""

import asyncio
import logging
from typing import Dict, Any, Optional

from fastmcp import FastMCP

from config import Config
from clients.census_client import CensusAPIClient
from services.demographic_service import DemographicService

# Configure logging
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = FastMCP("Market Analysis MCP Server")

# Global services
demographic_service: Optional[DemographicService] = None

async def ensure_services_initialized():
    """Initialize services if needed."""
    global demographic_service
    
    if demographic_service is None:
        try:
            # Validate configuration
            Config.validate()
            
            # Log API key status
            if Config.CENSUS_API_KEY:
                logger.info(f"Using Census API key: {Config.CENSUS_API_KEY[:8]}...")
            else:
                logger.warning("No Census API key found - using public access (rate limited)")
            
            # Initialize services
            census_client = CensusAPIClient(Config)
            await census_client.__aenter__()  # Initialize async client
            
            demographic_service = DemographicService(census_client)
            await demographic_service.initialize()
            
            logger.info("All services initialized successfully")
            
        except Exception as e:
            logger.error(f"Service initialization failed: {e}")
            raise

@mcp.tool()
async def get_county_demographics(location: str) -> Dict[str, Any]:
    """
    Retrieve comprehensive demographic data for a US county.
    
    Provides population, age distribution, gender breakdown, racial composition,
    Hispanic origin statistics, and median household income using both ACS
    1-year (2023) and 5-year (2019-2023) estimates.
    
    Args:
        location: County name (e.g., "Travis County, Texas") or 5-digit FIPS code
        
    Returns:
        Structured demographic data including population, age, gender, race,
        ethnicity, and income statistics with both 1-year and 5-year estimates
        
    Example:
        >>> await get_county_demographics("Travis County, Texas")
        {
            "fips": "48453",
            "name": "Travis County, Texas",
            "geography_level": "county",
            "population": {
                "total": {"acs_5yr": 1290188, "acs_1yr": 1318814},
                ...
            },
            ...
        }
    """
    try:
        await ensure_services_initialized()
        profile = await demographic_service.get_county_demographics(location)
        return profile.to_dict()
    except ValueError as e:
        logger.error(f"Invalid location '{location}': {e}")
        return {"error": str(e), "location": location}
    except Exception as e:
        logger.error(f"Error retrieving county demographics for '{location}': {e}")
        return {"error": f"Failed to retrieve demographics: {str(e)}", "location": location}

@mcp.tool()
async def get_state_demographics(state: str) -> Dict[str, Any]:
    """
    Retrieve comprehensive demographic data for a US state.
    
    Provides state-level population, age distribution, gender breakdown,
    racial composition, Hispanic origin statistics, and median household
    income using both ACS 1-year (2023) and 5-year (2019-2023) estimates.
    
    Args:
        state: State name (e.g., "Texas") or 2-digit state FIPS code
        
    Returns:
        Structured demographic data for the entire state
        
    Example:
        >>> await get_state_demographics("Texas")
        {
            "fips": "48",
            "name": "Texas",
            "geography_level": "state",
            ...
        }
    """
    try:
        await ensure_services_initialized()
        profile = await demographic_service.get_state_demographics(state)
        return profile.to_dict()
    except ValueError as e:
        logger.error(f"Invalid state '{state}': {e}")
        return {"error": str(e), "state": state}
    except Exception as e:
        logger.error(f"Error retrieving state demographics for '{state}': {e}")
        return {"error": f"Failed to retrieve demographics: {str(e)}", "state": state}

@mcp.tool()
async def get_national_demographics() -> Dict[str, Any]:
    """
    Retrieve comprehensive demographic data for the United States.
    
    Provides national-level population, age distribution, gender breakdown,
    racial composition, Hispanic origin statistics, and median household
    income using both ACS 1-year (2023) and 5-year (2019-2023) estimates.
    
    Returns:
        Structured demographic data for the entire United States
        
    Example:
        >>> await get_national_demographics()
        {
            "fips": "US",
            "name": "United States",
            "geography_level": "national",
            ...
        }
    """
    try:
        await ensure_services_initialized()
        profile = await demographic_service.get_national_demographics()
        return profile.to_dict()
    except Exception as e:
        logger.error(f"Error retrieving national demographics: {e}")
        return {"error": f"Failed to retrieve national demographics: {str(e)}"}

if __name__ == "__main__":
    mcp.run()
