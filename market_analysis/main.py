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
import ssl
from pathlib import Path

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions
import mcp.types as types

from config import Config
from clients.census_client import CensusAPIClient
from services.demographic_service import DemographicService

# Configure logging
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Initialize MCP server
server = Server("market-analysis-mcp")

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

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """
    List available tools.
    """
    return [
        types.Tool(
            name="get_county_demographics",
            description="Retrieve comprehensive demographic data for a US county",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "County name (e.g., 'Travis County, Texas') or 5-digit FIPS code"
                    }
                },
                "required": ["location"]
            }
        ),
        types.Tool(
            name="get_state_demographics",
            description="Retrieve comprehensive demographic data for a US state",
            inputSchema={
                "type": "object",
                "properties": {
                    "state": {
                        "type": "string",
                        "description": "State name (e.g., 'Texas') or 2-digit state FIPS code"
                    }
                },
                "required": ["state"]
            }
        ),
        types.Tool(
            name="get_national_demographics",
            description="Retrieve comprehensive demographic data for the United States",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        types.Tool(
            name="get_demographic_profile",
            description="Get demographic profile for any location with automatic geography detection",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "Location name (e.g., 'Travis County, Texas', 'Texas', 'United States')"
                    },
                    "geography_type": {
                        "type": "string",
                        "description": "Optional geography type hint",
                        "enum": ["county", "state", "national", "auto"],
                        "default": "auto"
                    }
                },
                "required": ["location"]
            }
        ),
        types.Tool(
            name="get_locations_list",
            description="Get a list of available locations for demographic queries",
            inputSchema={
                "type": "object",
                "properties": {
                    "geography_type": {
                        "type": "string",
                        "description": "Type of geography",
                        "enum": ["county", "state"],
                        "default": "county"
                    },
                    "state": {
                        "type": "string",
                        "description": "Optional state filter for counties (e.g., 'Texas', 'TX')"
                    }
                },
                "required": []
            }
        ),
        types.Tool(
            name="resolve_location",
            description="Resolve a location string to its standardized identifiers and metadata",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "Location name or code to resolve"
                    }
                },
                "required": ["location"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """
    Handle tool calls.
    """
    await ensure_services_initialized()

    if name == "get_county_demographics":
        result = await get_county_demographics(arguments["location"])
    elif name == "get_state_demographics":
        result = await get_state_demographics(arguments["state"])
    elif name == "get_national_demographics":
        result = await get_national_demographics()
    elif name == "get_demographic_profile":
        geography_type = arguments.get("geography_type", "auto")
        result = await get_demographic_profile(arguments["location"], geography_type)
    elif name == "get_locations_list":
        geography_type = arguments.get("geography_type", "county")
        state = arguments.get("state")
        result = await get_locations_list(geography_type, state)
    elif name == "resolve_location":
        result = await resolve_location(arguments["location"])
    else:
        raise ValueError(f"Unknown tool: {name}")

    return [types.TextContent(type="text", text=str(result))]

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

async def create_streamable_server():
    """Create and configure the StreamableHTTP MCP server."""

    # Create StreamableHTTP transport (session-based, will be created by session manager)
    # For now, we'll use a basic approach that doesn't require FastAPI

    # Initialize the server with basic options
    initialization_options = InitializationOptions(
        server_name="market-analysis-mcp",
        server_version="1.0.0",
        capabilities=server.get_capabilities(
            notification_options=NotificationOptions(),
            experimental_capabilities={}
        )
    )

    # Use server.run with stdio transport for now as a fallback
    from mcp.server.stdio import stdio_server
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream=read_stream,
            write_stream=write_stream,
            initialization_options=initialization_options
        )

async def main():
    """Main entry point - run the MCP server."""

    logger.info("Starting Market Analysis MCP server...")

    # Run the streamable HTTP MCP server
    await create_streamable_server()

async def create_self_signed_cert(cert_file: Path, key_file: Path):
    """Create a self-signed certificate for development HTTPS."""

    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        import datetime

        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )

        # Create certificate
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "CA"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "San Francisco"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Market Analysis MCP"),
            x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
        ])

        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.datetime.utcnow()
        ).not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                x509.IPAddress("127.0.0.1"),
            ]),
            critical=False,
        ).sign(private_key, hashes.SHA256())

        # Write private key
        with open(key_file, "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ))

        # Write certificate
        with open(cert_file, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))

        logger.info(f"Self-signed certificate created: {cert_file} and {key_file}")

    except ImportError:
        logger.error("cryptography library not found. Please install: pip install cryptography")
        raise
    except Exception as e:
        logger.error(f"Failed to create self-signed certificate: {e}")
        raise

if __name__ == "__main__":
    print("Starting market analysis MCP server...")
    asyncio.run(main())
