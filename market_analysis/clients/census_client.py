"""
Census API client for fetching demographic data.
"""

import logging
from typing import List, Dict, Any
import httpx

from config import Config

logger = logging.getLogger(__name__)

class CensusAPIClient:
    """
    Async client for Census ACS API data retrieval.
    
    Handles communication with the Census Bureau's API endpoints,
    including proper authentication and error handling.
    """
    
    def __init__(self, config: Config):
        """
        Initialize the Census API client.
        
        Args:
            config: Configuration object with API settings
        """
        self.config = config
        self.client = httpx.AsyncClient(timeout=config.REQUEST_TIMEOUT)
        
    # aenter performs setup before operation goes thru    
    async def __aenter__(self):
        """Async context manager entry."""
        return self

    # aexit performs cleanup     
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        try:
            await self.client.aclose()
        except Exception as e:
            logger.error(f"Error closing HTTP client: {e}")
    
    async def fetch_county_list(self) -> List[List[str]]:
        """
        Fetch list of all US counties with FIPS codes.
        
        Returns:
            Raw county data from Census API
            
        Raises:
            Exception: If API request fails or returns invalid data
        """
        variables = "NAME"
        geography = "county:*"
        
        url = f"{self.config.ACS_5YR_ENDPOINT}?get={variables}&for={geography}"
        if self.config.CENSUS_API_KEY:
            url += f"&key={self.config.CENSUS_API_KEY}"
        
        try:
            logger.info("Fetching county FIPS mapping from Census API...")
            response = await self.client.get(url)
            response.raise_for_status()
            
            data = response.json()
            if not data or len(data) < 2:
                raise ValueError("Invalid county data received from Census API")
            
            logger.info(f"Successfully fetched data for {len(data) - 1} counties")
            return data
            
        except Exception as e:
            logger.error(f"Failed to fetch county list: {e}")
            raise
    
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
            geography: Geographic specification (e.g., "county:453&in=state:48")
            dataset: "1yr" or "5yr" for estimate type
            
        Returns:
            Raw data rows from Census API
            
        Raises:
            Exception: If API request fails
        """
        endpoint = self.config.ACS_1YR_ENDPOINT if dataset == "1yr" else self.config.ACS_5YR_ENDPOINT
        var_string = ",".join(variables)
        
        # Build URL with API key if available
        url = f"{endpoint}?get={var_string}&for={geography}"
        if self.config.CENSUS_API_KEY:
            url += f"&key={self.config.CENSUS_API_KEY}"
        
        try:
            logger.debug(f"Fetching Census data: {dataset} dataset, {len(variables)} variables")
            response = await self.client.get(url)
            response.raise_for_status()
            
            data = response.json()
            if not data or len(data) < 2:
                logger.warning(f"No data returned for {geography} from {dataset} dataset")
                return []
                
            logger.debug(f"Successfully fetched {dataset} data: {len(data)} rows")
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
    
    async def fetch_chunked_data(
        self,
        variables: List[str],
        geography: str,
        dataset: str = "5yr"
    ) -> Dict[str, Any]:
        """
        Fetch ACS data in chunks to avoid URL length limits.
        
        Args:
            variables: List of ACS variable codes
            geography: Geographic specification
            dataset: "1yr" or "5yr" for estimate type
            
        Returns:
            Combined data dictionary from all chunks
        """
        try:
            # Split variables into smaller chunks
            chunk_size = self.config.VARIABLE_CHUNK_SIZE
            variable_chunks = [variables[i:i + chunk_size] for i in range(0, len(variables), chunk_size)]
            
            combined_data = {}
            
            for chunk in variable_chunks:
                chunk_data = await self.fetch_acs_data(chunk, geography, dataset)
                
                # Combine chunk data
                if chunk_data and len(chunk_data) > 1:
                    headers = chunk_data[0]
                    row = chunk_data[1]
                    for i, header in enumerate(headers):
                        if i < len(row):
                            combined_data[header] = row[i]
            
            return combined_data
        except Exception as e:
            logger.error(f"Error fetching chunked data for {geography} from {dataset} dataset: {e}")
            raise
