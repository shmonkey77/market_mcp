import asyncio
import logging
import time
from typing import Dict, Any, Optional

from mcp.server.fastmcp import FastMCP

from config import Config
from clients.census_client import CensusAPIClient
from services.demographic_service import DemographicService
from services.employment_service import EmploymentService
from services.business_service import BusinessService
from services.discovery_service import DiscoveryService

# Import centralized logging
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from logging_config import (
    setup_mcp_logging, 
    log_server_startup, 
    log_server_ready,
    log_request_start,
    log_request_success,
    log_request_error,
    log_data_summary
)

# Configure logging with enhanced formatting
logger = setup_mcp_logging(Config.LOG_LEVEL)

# Initialize FastMCP server
mcp = FastMCP("Market Analysis MCP Server")

# Global services
demographic_service: Optional[DemographicService] = None
employment_service: Optional[EmploymentService] = None
business_service: Optional[BusinessService] = None
discovery_service: Optional[DiscoveryService] = None

async def ensure_services_initialized():
    """Initialize services if needed."""
    global demographic_service, employment_service, business_service, discovery_service

    if demographic_service is None:
        try:
            logger.info("🔧 Initializing MCP services...")
            start_time = time.time()
            
            # Validate configuration
            Config.validate()
            logger.info("✅ Configuration validated")

            # Log API key status
            if Config.CENSUS_API_KEY:
                logger.info(f"🔑 Using Census API key: {Config.CENSUS_API_KEY[:8]}...")
            else:
                logger.warning("⚠️  No Census API key found - using public access (rate limited)")

            # Initialize Census client
            logger.info("📊 Initializing Census API client...")
            census_client = CensusAPIClient(Config)
            await census_client.__aenter__()  # Initialize async client
            logger.info("✅ Census API client initialized")

            # Initialize demographic service
            logger.info("👥 Initializing demographic service...")
            demographic_service = DemographicService(census_client)
            await demographic_service.initialize()
            logger.info("✅ Demographic service initialized")

            # Initialize BLS employment service
            logger.info("💼 Initializing employment service...")
            employment_service = EmploymentService()
            logger.info("✅ Employment service initialized")

            # Initialize CBP business service
            logger.info("🏢 Initializing business service...")
            business_service = BusinessService()
            logger.info("✅ Business service initialized")

            # Initialize discovery service for data.gov search
            logger.info("🔍 Initializing discovery service...")
            discovery_service = DiscoveryService()
            logger.info("✅ Discovery service initialized")

            total_time = time.time() - start_time
            logger.info(f"🎉 All services initialized successfully in {total_time:.2f}s")

        except Exception as e:
            logger.error(f"❌ Service initialization failed: {e}")
            raise


@mcp.tool()
async def get_county_demographics(location: str) -> Dict[str, Any]:
    """Retrieve comprehensive demographic data for a US county."""
    log_request_start(logger, "get_county_demographics", {"location": location})
    start_time = time.time()
    
    try:
        await ensure_services_initialized()
        profile = await demographic_service.get_county_demographics(location)
        
        duration = time.time() - start_time
        log_request_success(logger, "get_county_demographics", duration)
        log_data_summary(logger, "demographic", 1, location)
        
        return profile.to_dict()
    except Exception as e:
        duration = time.time() - start_time
        log_request_error(logger, "get_county_demographics", e, duration)
        raise

@mcp.tool()
async def get_state_demographics(state: str) -> Dict[str, Any]:
    """Retrieve comprehensive demographic data for a US state."""
    await ensure_services_initialized()
    profile = await demographic_service.get_state_demographics(state)
    return profile.to_dict()

@mcp.tool()
async def get_national_demographics() -> Dict[str, Any]:
    """Retrieve comprehensive demographic data for the United States."""
    await ensure_services_initialized()
    profile = await demographic_service.get_national_demographics()
    return profile.to_dict()

@mcp.tool()
async def get_demographic_profile(location: str, geography_type: str = "auto") -> Dict[str, Any]:
    """Get demographic profile for any location with automatic geography detection."""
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
    """Get a list of available locations for demographic queries."""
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
    """Resolve a location string to its standardized identifiers and metadata."""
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
    """Get comprehensive employment statistics from Bureau of Labor Statistics."""
    await ensure_services_initialized()
    return await employment_service.get_employment_stats(location, years)


@mcp.tool()
async def get_unemployment_rate(location: str, years: int = 5) -> Dict[str, Any]:
    """Get unemployment rate for a location from Bureau of Labor Statistics."""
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
    """Get County Business Patterns data showing business establishments and employment by industry."""
    await ensure_services_initialized()
    return await business_service.get_business_patterns(location, year, naics_code)


@mcp.tool()
async def get_industry_breakdown(
    location: str,
    year: int = 2021,
    naics_level: int = 2
) -> Dict[str, Any]:
    """Get business data broken down by industry sector."""
    await ensure_services_initialized()
    return await business_service.get_industry_breakdown(location, year, naics_level)


@mcp.tool()
async def get_top_industries(
    location: str,
    year: int = 2021,
    top_n: int = 10,
    sort_by: str = "employment"
) -> Dict[str, Any]:
    """Get top N industries for a location ranked by employment, establishments, or payroll."""
    await ensure_services_initialized()
    return await business_service.get_top_industries(location, year, top_n, sort_by)


# ============================================================================
# Data.gov Discovery Tools
# ============================================================================

@mcp.tool()
async def search_datagov(
    query: str,
    location: str = None,
    max_results: int = 10
) -> Dict[str, Any]:
    """Search data.gov catalog for datasets on any topic."""
    await ensure_services_initialized()
    return await discovery_service.search_datasets(query, location, max_results)


@mcp.tool()
async def get_dataset_details(dataset_id: str) -> Dict[str, Any]:
    """Get detailed information about a specific data.gov dataset."""
    await ensure_services_initialized()
    return await discovery_service.get_dataset_info(dataset_id)


if __name__ == "__main__":
    log_server_startup(logger, "MCP Server", 8000, "Market Analysis with Census, BLS, CBP, and Data.gov APIs")
    logger.info("🔧 Available tools: demographics, employment, business patterns, data discovery")
    mcp.run(transport="sse")
