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

from mcp.server.fastmcp import FastMCP

from config import Config
from clients.census_client import CensusAPIClient
from services.demographic_service import DemographicService
from services.employment_service import EmploymentService
from services.business_service import BusinessService

# Configure logging
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("Market Analysis MCP Server")

# Global services
demographic_service: Optional[DemographicService] = None
employment_service: Optional[EmploymentService] = None
business_service: Optional[BusinessService] = None

async def ensure_services_initialized():
    """Initialize services if needed."""
    global demographic_service, employment_service, business_service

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

            # Initialize BLS employment service
            employment_service = EmploymentService()
            logger.info("Employment service initialized")

            # Initialize CBP business service
            business_service = BusinessService()
            logger.info("Business service initialized")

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
    """
    await ensure_services_initialized()
    profile = await demographic_service.get_county_demographics(location)
    return profile.to_dict()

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
    """
    await ensure_services_initialized()
    profile = await demographic_service.get_state_demographics(state)
    return profile.to_dict()

@mcp.tool()
async def get_national_demographics() -> Dict[str, Any]:
    """
    Retrieve comprehensive demographic data for the United States.

    Provides national-level population, age distribution, gender breakdown,
    racial composition, Hispanic origin statistics, and median household
    income using both ACS 1-year (2023) and 5-year (2019-2023) estimates.

    Returns:
        Structured demographic data for the entire United States
    """
    await ensure_services_initialized()
    profile = await demographic_service.get_national_demographics()
    return profile.to_dict()

@mcp.tool()
async def get_demographic_profile(location: str, geography_type: str = "auto") -> Dict[str, Any]:
    """
    Get demographic profile for any location with automatic geography detection.

    This unified tool automatically determines if the location is a county, state,
    or national level request and returns the appropriate demographic data.

    Args:
        location: Location name (e.g., "Travis County, Texas", "Texas", "United States")
        geography_type: Optional geography type hint ("county", "state", "national", "auto")

    Returns:
        Comprehensive demographic profile for the specified location
    """
    await ensure_services_initialized()

    location_lower = location.lower().strip()

    # Auto-detect geography type if not specified or set to auto
    if geography_type == "auto":
        if location_lower in ["united states", "usa", "us", "america"]:
            geography_type = "national"
        elif "county" in location_lower or len(location_lower) == 5 and location_lower.isdigit():
            geography_type = "county"
        else:
            geography_type = "state"

    # Route to appropriate service method
    if geography_type == "national":
        profile = await demographic_service.get_national_demographics()
    elif geography_type == "county":
        profile = await demographic_service.get_county_demographics(location)
    elif geography_type == "state":
        profile = await demographic_service.get_state_demographics(location)
    else:
        raise ValueError(f"Invalid geography_type: {geography_type}. Must be 'county', 'state', 'national', or 'auto'")

    return profile.to_dict()

@mcp.tool()
async def get_locations_list(geography_type: str = "county", state: str = None) -> Dict[str, Any]:
    """
    Get a list of available locations for demographic queries.

    Args:
        geography_type: Type of geography ("county", "state")
        state: Optional state filter for counties (e.g., "Texas", "TX")

    Returns:
        List of available locations with their identifiers
    """
    await ensure_services_initialized()

    if geography_type == "state":
        # Return all available states
        states = list(demographic_service.fips_resolver._state_fips_map.keys())
        state_data = [{"name": state.title(), "fips": demographic_service.fips_resolver._state_fips_map[state]}
                     for state in sorted(states)]
        return {"geography_type": "state", "locations": state_data}

    elif geography_type == "county":
        # Return counties, optionally filtered by state
        counties = []

        if state:
            # Filter counties by state
            state_fips = demographic_service.fips_resolver.resolve_state_fips(state)
            if not state_fips:
                raise ValueError(f"Invalid state: {state}")

            if state_fips in demographic_service.fips_resolver._county_cache:
                county_data = demographic_service.fips_resolver._county_cache[state_fips]
                for county_name, fips in sorted(county_data.items()):
                    counties.append({"name": county_name.title(), "fips": fips})
        else:
            # Return all counties
            for county_name, fips in sorted(demographic_service.fips_resolver._fips_cache.items()):
                counties.append({"name": county_name.title(), "fips": fips})

        return {"geography_type": "county", "state_filter": state, "locations": counties}

    else:
        raise ValueError(f"Invalid geography_type: {geography_type}. Must be 'county' or 'state'")

@mcp.tool()
async def resolve_location(location: str) -> Dict[str, Any]:
    """
    Resolve a location string to its standardized identifiers and metadata.

    Args:
        location: Location name or code to resolve

    Returns:
        Resolved location information including FIPS codes, full names, and geography type
    """
    await ensure_services_initialized()

    location_lower = location.lower().strip()
    result = {"input_location": location, "resolved": False}

    # Try to resolve as county first
    county_fips = demographic_service.fips_resolver.resolve_county_fips(location)
    if county_fips:
        # Find the full county name
        for name, fips in demographic_service.fips_resolver._fips_cache.items():
            if fips == county_fips:
                result.update({
                    "resolved": True,
                    "geography_type": "county",
                    "fips_code": county_fips,
                    "state_fips": county_fips[:2],
                    "county_fips": county_fips[2:],
                    "full_name": name.title()
                })
                break
        return result

    # Try to resolve as state
    state_fips = demographic_service.fips_resolver.resolve_state_fips(location)
    if state_fips:
        # Find the full state name
        for name, fips in demographic_service.fips_resolver._state_fips_map.items():
            if fips == state_fips:
                result.update({
                    "resolved": True,
                    "geography_type": "state",
                    "fips_code": state_fips,
                    "full_name": name.title()
                })
                break
        return result

    # Check if it's a national-level request
    if location_lower in ["united states", "usa", "us", "america"]:
        result.update({
            "resolved": True,
            "geography_type": "national",
            "fips_code": "US",
            "full_name": "United States"
        })
        return result

    # Could not resolve
    result["error"] = f"Could not resolve location '{location}' to any known geography"
    return result


# ============================================================================
# Bureau of Labor Statistics (BLS) Tools
# ============================================================================

@mcp.tool()
async def get_employment_statistics(location: str, years: int = 5) -> Dict[str, Any]:
    """
    Get comprehensive employment statistics from Bureau of Labor Statistics.

    Provides labor force, employed, unemployed, and unemployment rate data
    with historical time series.

    Args:
        location: Location name (e.g., "Santa Clara County, California" or "California")
        years: Number of years of historical data (default: 5)

    Returns:
        Employment statistics including:
        - Labor force size
        - Number employed
        - Number unemployed
        - Unemployment rate
        - Historical time series for each metric
    """
    await ensure_services_initialized()
    return await employment_service.get_employment_stats(location, years)


@mcp.tool()
async def get_unemployment_rate(location: str, years: int = 5) -> Dict[str, Any]:
    """
    Get unemployment rate for a location from Bureau of Labor Statistics.

    Args:
        location: Location name (e.g., "Santa Clara County, California")
        years: Number of years of historical data (default: 5)

    Returns:
        Unemployment rate data with historical time series
    """
    await ensure_services_initialized()
    return await employment_service.get_unemployment_rate(location, years)


# ============================================================================
# Census County Business Patterns (CBP) Tools
# ============================================================================

@mcp.tool()
async def get_business_patterns(
    location: str,
    year: int = 2021,
    naics_code: str = None
) -> Dict[str, Any]:
    """
    Get County Business Patterns data showing business establishments and employment by industry.

    Args:
        location: Location name (e.g., "Santa Clara County, California")
        year: Data year (2017-2021 available, default: 2021)
        naics_code: Optional NAICS industry code for filtering (2-6 digits)

    Returns:
        Business patterns data including:
        - Number of establishments by industry
        - Employment by industry
        - Annual payroll by industry
        - NAICS industry classifications

    Example NAICS codes:
        - 62: Health Care and Social Assistance
        - 54: Professional, Scientific, and Technical Services
        - 72: Accommodation and Food Services
    """
    await ensure_services_initialized()
    return await business_service.get_business_patterns(location, year, naics_code)


@mcp.tool()
async def get_industry_breakdown(
    location: str,
    year: int = 2021,
    naics_level: int = 2
) -> Dict[str, Any]:
    """
    Get business data broken down by industry sector.

    Args:
        location: Location name
        year: Data year (2017-2021 available)
        naics_level: NAICS detail level (2=sector, 3=subsector, 4-6=detailed)

    Returns:
        Industry breakdown with establishments, employment, and payroll by sector

    NAICS Levels:
        - 2 digits: Sector (e.g., 62 = Health Care)
        - 3 digits: Subsector (e.g., 621 = Ambulatory Health Care)
        - 4+ digits: More detailed industry classifications
    """
    await ensure_services_initialized()
    return await business_service.get_industry_breakdown(location, year, naics_level)


@mcp.tool()
async def get_top_industries(
    location: str,
    year: int = 2021,
    top_n: int = 10,
    sort_by: str = "employment"
) -> Dict[str, Any]:
    """
    Get top N industries for a location ranked by employment, establishments, or payroll.

    Args:
        location: Location name (e.g., "Santa Clara County, California")
        year: Data year (2017-2021 available)
        top_n: Number of top industries to return (default: 10)
        sort_by: Ranking metric - "employment", "establishments", or "payroll" (default: "employment")

    Returns:
        Top industries ranked by the specified metric with full business data
    """
    await ensure_services_initialized()
    return await business_service.get_top_industries(location, year, top_n, sort_by)


if __name__ == "__main__":
    mcp.run(transport="sse")
