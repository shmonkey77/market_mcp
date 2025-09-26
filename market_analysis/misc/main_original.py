"""
Market Analysis MCP Server

A comprehensive MCP server for demographic and market analysis using Census ACS data.
Provides county, state, and national level demographic data including population,
age distribution, gender, race, ethnicity, and income statistics.

Uses both ACS 1-year (2023) and 5-year (2019-2023) estimates for comprehensive coverage.
"""
import asyncio
import logging
import os
from typing import Any, Dict, List, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum

import httpx
from fastmcp import FastMCP

# Load environment variables
try:
    from dotenv import load_dotenv
    import os
    # Load from parent directory where .env file is located
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    load_dotenv(env_path)
except ImportError:
    pass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Census API configuration
CENSUS_API_BASE = "https://api.census.gov/data"
CENSUS_API_KEY = os.environ.get("CENSUS_API_KEY")
ACS_1YR_ENDPOINT = f"{CENSUS_API_BASE}/2023/acs/acs1"
ACS_5YR_ENDPOINT = f"{CENSUS_API_BASE}/2023/acs/acs5"

class GeographyLevel(str, Enum):
    """Geographic levels supported by the server."""
    COUNTY = "county"
    STATE = "state"
    NATIONAL = "national"

@dataclass
class EstimateData:
    """Container for ACS estimate data with both 1-year and 5-year values."""
    acs_5yr: Optional[int] = None
    acs_1yr: Optional[int] = None

@dataclass
class DemographicData:
    """Complete demographic data structure for a geographic area."""
    fips: str
    name: str
    geography_level: str
    population: Dict[str, Any]
    race: Dict[str, EstimateData]
    hispanic_origin: Dict[str, EstimateData]
    median_income: EstimateData

class CensusAPIClient:
    """
    Async client for Census ACS API data retrieval.
    
    Handles both 1-year and 5-year ACS estimates with proper error handling
    and data validation. Manages FIPS code resolution and caching.
    """
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=60.0)
        self._fips_cache: Dict[str, str] = {}
        self._county_cache: Dict[str, Dict[str, str]] = {}
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    async def initialize_fips_mapping(self) -> None:
        """
        Initialize FIPS code mapping by fetching all US counties.
        
        Creates a comprehensive mapping of county names to FIPS codes
        for programmatic resolution of geographic queries.
        """
        try:
            # Get all counties with their FIPS codes and names
            variables = "NAME"
            geography = "county:*"
            
            url = f"{ACS_5YR_ENDPOINT}?get={variables}&for={geography}"
            if CENSUS_API_KEY:
                url += f"&key={CENSUS_API_KEY}"
            
            response = await self.client.get(url)
            response.raise_for_status()
            
            data = response.json()
            if not data or len(data) < 2:
                raise ValueError("Invalid county data received from Census API")
            
            headers = data[0]
            name_idx = headers.index("NAME")
            state_idx = headers.index("state")
            county_idx = headers.index("county")
            
            for row in data[1:]:
                county_name = row[name_idx]
                state_fips = row[state_idx]
                county_fips = row[county_idx]
                full_fips = f"{state_fips}{county_fips}"
                
                # Store multiple lookup formats
                self._fips_cache[county_name.lower()] = full_fips
                
                # Cache by state for efficient lookups
                if state_fips not in self._county_cache:
                    self._county_cache[state_fips] = {}
                self._county_cache[state_fips][county_name.lower()] = full_fips
                
            logger.info(f"Initialized FIPS mapping for {len(self._fips_cache)} counties")
            
        except Exception as e:
            logger.error(f"Failed to initialize FIPS mapping: {e}")
            raise
    
    def resolve_fips_code(self, location: str) -> Optional[str]:
        """
        Resolve a location name to its FIPS code.
        
        Args:
            location: County name, state name, or FIPS code
            
        Returns:
            5-digit FIPS code if found, None otherwise
        """
        location_lower = location.lower().strip()
        
        # Check if it's already a FIPS code
        if location_lower.isdigit() and len(location_lower) == 5:
            return location_lower
        
        # Direct lookup in cache
        return self._fips_cache.get(location_lower)
    
    async def fetch_acs_data(
        self, 
        variables: List[str], 
        geography: str,
        dataset: str = "5yr"
    ) -> List[List[str]]:
        """
        Fetch ACS data from Census API.
        
        Args:
            variables: List of ACS variable codes
            geography: Geographic specification (e.g., "county:48453")
            dataset: "1yr" or "5yr" for estimate type
            
        Returns:
            Raw data rows from Census API
        """
        endpoint = ACS_1YR_ENDPOINT if dataset == "1yr" else ACS_5YR_ENDPOINT
        var_string = ",".join(variables)
        
        # Build URL with API key if available
        url = f"{endpoint}?get={var_string}&for={geography}"
        if CENSUS_API_KEY:
            url += f"&key={CENSUS_API_KEY}"
        
        try:
            logger.info(f"Fetching Census data from: {url}")
            response = await self.client.get(url)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Census API response: {data[:2] if data else 'No data'}")
            if not data or len(data) < 2:
                logger.warning(f"No data returned for {geography} from {dataset} dataset")
                return []
                
            return data
            
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 400:
                logger.warning(f"Data not available for {geography} in {dataset} dataset")
                return []
            elif e.response.status_code == 403:
                logger.error("Census API access forbidden - check API key")
                raise ValueError("Census API access denied - invalid or missing API key")
            raise
        except Exception as e:
            logger.error(f"Error fetching ACS data: {e}")
            raise
    
    def _safe_int(self, value: str) -> Optional[int]:
        """Safely convert string to integer, handling Census null values."""
        if value in [None, "", "-", "null"]:
            return None
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return None
    
    async def get_demographic_data(self, fips_code: str, geography_level: GeographyLevel) -> DemographicData:
        """
        Retrieve comprehensive demographic data for a geographic area.
        
        Args:
            fips_code: 5-digit FIPS code for the area
            geography_level: Level of geography (county, state, national)
            
        Returns:
            Complete demographic data structure
        """
        # Define all required ACS variables
        variables = [
            # Population
            "B01003_001E",  # Total population
            # Age distribution (B01001)
            "B01001_003E", "B01001_004E", "B01001_005E", "B01001_006E",  # Male 0-14
            "B01001_027E", "B01001_028E", "B01001_029E", "B01001_030E",  # Female 0-14
            "B01001_007E", "B01001_008E", "B01001_009E", "B01001_010E",  # Male 15-24
            "B01001_031E", "B01001_032E", "B01001_033E", "B01001_034E",  # Female 15-24
            "B01001_011E", "B01001_012E", "B01001_013E", "B01001_014E",  # Male 25-44
            "B01001_035E", "B01001_036E", "B01001_037E", "B01001_038E",  # Female 25-44
            "B01001_015E", "B01001_016E", "B01001_017E", "B01001_018E",  # Male 45-64
            "B01001_039E", "B01001_040E", "B01001_041E", "B01001_042E",  # Female 45-64
            "B01001_019E", "B01001_020E", "B01001_021E", "B01001_022E",  # Male 65+
            "B01001_043E", "B01001_044E", "B01001_045E", "B01001_046E",  # Female 65+
            # Gender totals
            "B01001_002E",  # Male total
            "B01001_026E",  # Female total
            # Race (B02001)
            "B02001_002E",  # White alone
            "B02001_003E",  # Black alone
            "B02001_005E",  # Asian alone
            "B02001_008E",  # Other race alone
            # Hispanic origin (B03003)
            "B03003_002E",  # Not Hispanic or Latino
            "B03003_003E",  # Hispanic or Latino
            # Median household income
            "B19013_001E",  # Median household income
            # Geography name
            "NAME"
        ]
        
        # Determine geography specification
        if geography_level == GeographyLevel.COUNTY:
            state_fips = fips_code[:2]
            county_fips = fips_code[2:]
            geo_spec = f"county:{county_fips}&in=state:{state_fips}"
        elif geography_level == GeographyLevel.STATE:
            geo_spec = f"state:{fips_code[:2]}"
        else:  # National
            geo_spec = "us:*"
        
        # Split variables into smaller chunks to avoid URL length limits
        chunk_size = 20  # Limit to 20 variables per request
        variable_chunks = [variables[i:i + chunk_size] for i in range(0, len(variables), chunk_size)]
        
        # Fetch data in chunks and combine
        data_5yr_combined = {}
        data_1yr_combined = {}
        
        for chunk in variable_chunks:
            chunk_data_5yr = await self.fetch_acs_data(chunk, geo_spec, "5yr")
            chunk_data_1yr = await self.fetch_acs_data(chunk, geo_spec, "1yr")
            
            # Combine chunk data
            if chunk_data_5yr and len(chunk_data_5yr) > 1:
                headers_5yr = chunk_data_5yr[0]
                row_5yr = chunk_data_5yr[1]
                for i, header in enumerate(headers_5yr):
                    if i < len(row_5yr):
                        data_5yr_combined[header] = row_5yr[i]
            
            if chunk_data_1yr and len(chunk_data_1yr) > 1:
                headers_1yr = chunk_data_1yr[0]
                row_1yr = chunk_data_1yr[1]
                for i, header in enumerate(headers_1yr):
                    if i < len(row_1yr):
                        data_1yr_combined[header] = row_1yr[i]
        
        # Convert combined data back to the expected format
        data_5yr = []
        data_1yr = []
        
        if data_5yr_combined:
            headers = list(data_5yr_combined.keys())
            values = [data_5yr_combined[h] for h in headers]
            data_5yr = [headers, values]
            
        if data_1yr_combined:
            headers = list(data_1yr_combined.keys())
            values = [data_1yr_combined[h] for h in headers]
            data_1yr = [headers, values]
        
        # Process data
        def process_data_row(data_rows: List[List[str]]) -> Optional[Dict[str, Any]]:
            if not data_rows or len(data_rows) < 2:
                return None
            
            headers = data_rows[0]
            row = data_rows[1]
            
            result = {}
            for i, header in enumerate(headers):
                if i < len(row):
                    result[header] = self._safe_int(row[i]) if header != "NAME" else row[i]
            return result
        
        processed_5yr = process_data_row(data_5yr)
        processed_1yr = process_data_row(data_1yr)
        
        if not processed_5yr and not processed_1yr:
            raise ValueError(f"No data available for FIPS {fips_code}")
        
        # Use 5yr data as primary, 1yr as secondary
        primary_data = processed_5yr or processed_1yr
        
        # Calculate age distributions
        def calc_age_group(male_vars: List[str], female_vars: List[str], data_5yr: Dict, data_1yr: Dict) -> EstimateData:
            val_5yr = None
            val_1yr = None
            
            if data_5yr:
                male_sum = sum(data_5yr.get(var, 0) or 0 for var in male_vars)
                female_sum = sum(data_5yr.get(var, 0) or 0 for var in female_vars)
                val_5yr = male_sum + female_sum if male_sum or female_sum else None
                
            if data_1yr:
                male_sum = sum(data_1yr.get(var, 0) or 0 for var in male_vars)
                female_sum = sum(data_1yr.get(var, 0) or 0 for var in female_vars)
                val_1yr = male_sum + female_sum if male_sum or female_sum else None
                
            return EstimateData(acs_5yr=val_5yr, acs_1yr=val_1yr)
        
        # Build demographic data structure
        demo_data = DemographicData(
            fips=fips_code,
            name=primary_data.get("NAME", f"FIPS {fips_code}"),
            geography_level=geography_level.value,
            population={
                "total": EstimateData(
                    acs_5yr=processed_5yr.get("B01003_001E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B01003_001E") if processed_1yr else None
                ),
                "age_distribution": {
                    "0-14": calc_age_group(
                        ["B01001_003E", "B01001_004E", "B01001_005E", "B01001_006E"],
                        ["B01001_027E", "B01001_028E", "B01001_029E", "B01001_030E"],
                        processed_5yr or {}, processed_1yr or {}
                    ),
                    "15-24": calc_age_group(
                        ["B01001_007E", "B01001_008E", "B01001_009E", "B01001_010E"],
                        ["B01001_031E", "B01001_032E", "B01001_033E", "B01001_034E"],
                        processed_5yr or {}, processed_1yr or {}
                    ),
                    "25-44": calc_age_group(
                        ["B01001_011E", "B01001_012E", "B01001_013E", "B01001_014E"],
                        ["B01001_035E", "B01001_036E", "B01001_037E", "B01001_038E"],
                        processed_5yr or {}, processed_1yr or {}
                    ),
                    "45-64": calc_age_group(
                        ["B01001_015E", "B01001_016E", "B01001_017E", "B01001_018E"],
                        ["B01001_039E", "B01001_040E", "B01001_041E", "B01001_042E"],
                        processed_5yr or {}, processed_1yr or {}
                    ),
                    "65+": calc_age_group(
                        ["B01001_019E", "B01001_020E", "B01001_021E", "B01001_022E"],
                        ["B01001_043E", "B01001_044E", "B01001_045E", "B01001_046E"],
                        processed_5yr or {}, processed_1yr or {}
                    )
                },
                "gender": {
                    "male": EstimateData(
                        acs_5yr=processed_5yr.get("B01001_002E") if processed_5yr else None,
                        acs_1yr=processed_1yr.get("B01001_002E") if processed_1yr else None
                    ),
                    "female": EstimateData(
                        acs_5yr=processed_5yr.get("B01001_026E") if processed_5yr else None,
                        acs_1yr=processed_1yr.get("B01001_026E") if processed_1yr else None
                    )
                }
            },
            race={
                "white": EstimateData(
                    acs_5yr=processed_5yr.get("B02001_002E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B02001_002E") if processed_1yr else None
                ),
                "black": EstimateData(
                    acs_5yr=processed_5yr.get("B02001_003E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B02001_003E") if processed_1yr else None
                ),
                "asian": EstimateData(
                    acs_5yr=processed_5yr.get("B02001_005E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B02001_005E") if processed_1yr else None
                ),
                "other": EstimateData(
                    acs_5yr=processed_5yr.get("B02001_008E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B02001_008E") if processed_1yr else None
                )
            },
            hispanic_origin={
                "non_hispanic": EstimateData(
                    acs_5yr=processed_5yr.get("B03003_002E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B03003_002E") if processed_1yr else None
                ),
                "hispanic": EstimateData(
                    acs_5yr=processed_5yr.get("B03003_003E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B03003_003E") if processed_1yr else None
                )
            },
            median_income=EstimateData(
                acs_5yr=processed_5yr.get("B19013_001E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B19013_001E") if processed_1yr else None
            )
        )
        
        return demo_data

# Initialize MCP server
mcp = FastMCP("Market Analysis MCP Server")

# Global census client
census_client: Optional[CensusAPIClient] = None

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
    global census_client
    
    # Ensure client is initialized
    await ensure_client_initialized()
    
    # Resolve FIPS code
    fips_code = census_client.resolve_fips_code(location)
    if not fips_code:
        raise ValueError(f"Could not resolve location '{location}' to FIPS code")
    
    # Get demographic data
    demo_data = await census_client.get_demographic_data(fips_code, GeographyLevel.COUNTY)
    
    # Convert to dictionary format
    def estimate_to_dict(est: EstimateData) -> Dict[str, Optional[int]]:
        return {"acs_5yr": est.acs_5yr, "acs_1yr": est.acs_1yr}
    
    result = {
        "fips": demo_data.fips,
        "name": demo_data.name,
        "geography_level": demo_data.geography_level,
        "population": {
            "total": estimate_to_dict(demo_data.population["total"]),
            "age_distribution": {
                age_group: estimate_to_dict(data)
                for age_group, data in demo_data.population["age_distribution"].items()
            },
            "gender": {
                gender: estimate_to_dict(data)
                for gender, data in demo_data.population["gender"].items()
            }
        },
        "race": {
            race: estimate_to_dict(data)
            for race, data in demo_data.race.items()
        },
        "hispanic_origin": {
            origin: estimate_to_dict(data)
            for origin, data in demo_data.hispanic_origin.items()
        },
        "median_income": estimate_to_dict(demo_data.median_income)
    }
    
    return result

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
    global census_client
    
    # Ensure client is initialized
    await ensure_client_initialized()
    
    # State FIPS mapping
    state_fips_map = {
        "alabama": "01", "alaska": "02", "arizona": "04", "arkansas": "05",
        "california": "06", "colorado": "08", "connecticut": "09", "delaware": "10",
        "florida": "12", "georgia": "13", "hawaii": "15", "idaho": "16",
        "illinois": "17", "indiana": "18", "iowa": "19", "kansas": "20",
        "kentucky": "21", "louisiana": "22", "maine": "23", "maryland": "24",
        "massachusetts": "25", "michigan": "26", "minnesota": "27", "mississippi": "28",
        "missouri": "29", "montana": "30", "nebraska": "31", "nevada": "32",
        "new hampshire": "33", "new jersey": "34", "new mexico": "35", "new york": "36",
        "north carolina": "37", "north dakota": "38", "ohio": "39", "oklahoma": "40",
        "oregon": "41", "pennsylvania": "42", "rhode island": "44", "south carolina": "45",
        "south dakota": "46", "tennessee": "47", "texas": "48", "utah": "49",
        "vermont": "50", "virginia": "51", "washington": "53", "west virginia": "54",
        "wisconsin": "55", "wyoming": "56"
    }
    
    state_lower = state.lower().strip()
    if state_lower.isdigit() and len(state_lower) == 2:
        state_fips = state_lower
    else:
        state_fips = state_fips_map.get(state_lower)
        if not state_fips:
            raise ValueError(f"Could not resolve state '{state}' to FIPS code")
    
    # Get demographic data
    demo_data = await census_client.get_demographic_data(state_fips, GeographyLevel.STATE)
    
    # Convert to dictionary format
    def estimate_to_dict(est: EstimateData) -> Dict[str, Optional[int]]:
        return {"acs_5yr": est.acs_5yr, "acs_1yr": est.acs_1yr}
    
    result = {
        "fips": demo_data.fips,
        "name": demo_data.name,
        "geography_level": demo_data.geography_level,
        "population": {
            "total": estimate_to_dict(demo_data.population["total"]),
            "age_distribution": {
                age_group: estimate_to_dict(data)
                for age_group, data in demo_data.population["age_distribution"].items()
            },
            "gender": {
                gender: estimate_to_dict(data)
                for gender, data in demo_data.population["gender"].items()
            }
        },
        "race": {
            race: estimate_to_dict(data)
            for race, data in demo_data.race.items()
        },
        "hispanic_origin": {
            origin: estimate_to_dict(data)
            for origin, data in demo_data.hispanic_origin.items()
        },
        "median_income": estimate_to_dict(demo_data.median_income)
    }
    
    return result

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
    global census_client
    
    # Ensure client is initialized
    await ensure_client_initialized()
    
    # Get demographic data for US
    demo_data = await census_client.get_demographic_data("US", GeographyLevel.NATIONAL)
    
    # Convert to dictionary format
    def estimate_to_dict(est: EstimateData) -> Dict[str, Optional[int]]:
        return {"acs_5yr": est.acs_5yr, "acs_1yr": est.acs_1yr}
    
    result = {
        "fips": demo_data.fips,
        "name": demo_data.name,
        "geography_level": demo_data.geography_level,
        "population": {
            "total": estimate_to_dict(demo_data.population["total"]),
            "age_distribution": {
                age_group: estimate_to_dict(data)
                for age_group, data in demo_data.population["age_distribution"].items()
            },
            "gender": {
                gender: estimate_to_dict(data)
                for gender, data in demo_data.population["gender"].items()
            }
        },
        "race": {
            race: estimate_to_dict(data)
            for race, data in demo_data.race.items()
        },
        "hispanic_origin": {
            origin: estimate_to_dict(data)
            for origin, data in demo_data.hispanic_origin.items()
        },
        "median_income": estimate_to_dict(demo_data.median_income)
    }
    
    return result

async def ensure_client_initialized():
    """Ensure the Census API client is initialized."""
    global census_client
    
    if census_client is None:
        try:
            # Log API key status
            if CENSUS_API_KEY:
                logger.info(f"Using Census API key: {CENSUS_API_KEY[:8]}...")
            else:
                logger.warning("No Census API key found - using public access (rate limited)")
            
            # Initialize Census API client
            census_client = CensusAPIClient()
            await census_client.__aenter__()
            
            # Initialize FIPS mapping
            logger.info("Initializing FIPS code mapping...")
            await census_client.initialize_fips_mapping()
            logger.info("FIPS mapping initialized successfully")
            
        except Exception as e:
            logger.error(f"Server initialization failed: {e}")
            raise

if __name__ == "__main__":
    mcp.run()
