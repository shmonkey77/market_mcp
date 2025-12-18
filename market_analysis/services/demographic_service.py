"""
Demographic data service for business logic and data orchestration.
"""

import logging
from typing import Optional

from models.demographics import DemographicProfile, GeographyLevel
from clients.census_client import CensusAPIClient
from utils.fips_resolver import FIPSResolver
from utils.data_processors import DataProcessor
from config import Config

logger = logging.getLogger(__name__)

class DemographicService:
    """
    Service for demographic data retrieval and processing.
    
    Orchestrates Census API calls, FIPS resolution, and data transformation
    to provide clean demographic profiles.
    """
    
    def __init__(self, census_client: CensusAPIClient):
        """
        Initialize the demographic service.
        
        Args:
            census_client: Configured Census API client
        """
        self.census_client = census_client
        self.fips_resolver = FIPSResolver()
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize the service by loading FIPS mapping data."""
        if self._initialized:
            return
        
        try:
            logger.info("Initializing demographic service...")
            
            # Load county FIPS mapping
            county_data = await self.census_client.fetch_county_list()
            self.fips_resolver.load_county_mapping(county_data)
            
            self._initialized = True
            logger.info("Demographic service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize demographic service: {e}")
            raise
    
    async def get_county_demographics(self, location: str) -> DemographicProfile:
        """
        Get demographic data for a US county.
        
        Args:
            location: County name or 5-digit FIPS code
            
        Returns:
            Complete demographic profile for the county
            
        Raises:
            ValueError: If location cannot be resolved or no data available
        """
        try:
            await self.initialize()
            
            # Resolve FIPS code
            fips_code = self.fips_resolver.resolve_county_fips(location)
            if not fips_code:
                raise ValueError(f"Could not resolve location '{location}' to FIPS code")
            
            return await self._get_demographic_data(fips_code, GeographyLevel.COUNTY)
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error getting county demographics for '{location}': {e}")
            raise
    
    async def get_state_demographics(self, state: str) -> DemographicProfile:
        """
        Get demographic data for a US state.
        
        Args:
            state: State name or 2-digit FIPS code
            
        Returns:
            Complete demographic profile for the state
            
        Raises:
            ValueError: If state cannot be resolved or no data available
        """
        try:
            await self.initialize()
            
            # Resolve state FIPS code
            state_fips = self.fips_resolver.resolve_state_fips(state)
            if not state_fips:
                raise ValueError(f"Could not resolve state '{state}' to FIPS code")
            
            return await self._get_demographic_data(state_fips, GeographyLevel.STATE)
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error getting state demographics for '{state}': {e}")
            raise
    
    async def get_national_demographics(self) -> DemographicProfile:
        """
        Get demographic data for the United States.
        
        Returns:
            Complete demographic profile for the nation
        """
        try:
            await self.initialize()
            return await self._get_demographic_data("US", GeographyLevel.NATIONAL)
        except Exception as e:
            logger.error(f"Error getting national demographics: {e}")
            raise
    
    async def _get_demographic_data(self, fips_code: str, geography_level: GeographyLevel) -> DemographicProfile:
        """
        Internal method to fetch and process demographic data.
        
        Args:
            fips_code: Geographic FIPS code
            geography_level: Level of geography
            
        Returns:
            Complete demographic profile
        """
        try:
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
            
            # Fetch data using chunked approach
            logger.info(f"Fetching demographic data for {geography_level.value}: {fips_code}")
            
            data_5yr_combined = await self.census_client.fetch_chunked_data(variables, geo_spec, "5yr")
            data_1yr_combined = await self.census_client.fetch_chunked_data(variables, geo_spec, "1yr")
            
            # Process the combined data
            processed_5yr = data_5yr_combined if data_5yr_combined else None
            processed_1yr = data_1yr_combined if data_1yr_combined else None
            
            # Convert to proper data types
            if processed_5yr:
                for key, value in processed_5yr.items():
                    if key != "NAME":
                        processed_5yr[key] = DataProcessor.safe_int(value)
            
            if processed_1yr:
                for key, value in processed_1yr.items():
                    if key != "NAME":
                        processed_1yr[key] = DataProcessor.safe_int(value)
            
            # Build and return demographic profile
            return DataProcessor.build_demographic_profile(
                processed_5yr, processed_1yr, fips_code, geography_level
            )
        except Exception as e:
            logger.error(f"Error fetching demographic data for {geography_level.value} {fips_code}: {e}")
            raise
