"""
Service for employment data from Bureau of Labor Statistics.
"""

import logging
from typing import Dict, Any, Optional

from market_analysis.clients.bls_client import BLSClient
from market_analysis.utils.fips_resolver import FIPSResolver

logger = logging.getLogger(__name__)


class EmploymentService:
    """Service for fetching and processing BLS employment data."""

    def __init__(self):
        """Initialize employment service with BLS client."""
        self.bls_client = BLSClient()
        self.fips_resolver = FIPSResolver()

    async def get_employment_stats(
        self,
        location: str,
        years: int = 5
    ) -> Dict[str, Any]:
        """
        Get employment statistics for a location.

        Args:
            location: Location name (e.g., "Santa Clara County, California" or "California")
            years: Number of years of historical data

        Returns:
            Employment data including labor force, employed, unemployed, unemployment rate
        """
        try:
            # Resolve location to FIPS
            resolved = self.fips_resolver.resolve_location(location)

            if not resolved:
                return {"error": f"Could not resolve location: {location}"}

            state_fips = resolved["state_fips"]
            county_fips = resolved.get("county_fips")

            # Get BLS area code
            area_code = self.bls_client.get_area_code_from_fips(state_fips, county_fips)

            # Fetch employment data
            data = await self.bls_client.get_employment_data(area_code, years=years)

            # Add location context
            result = {
                "location": resolved["full_name"],
                "fips_code": resolved["fips_code"],
                "geography_type": resolved["geography_type"],
                **data
            }

            logger.info(f"Successfully fetched employment data for {location}")
            return result

        except Exception as e:
            logger.error(f"Error fetching employment data for {location}: {e}")
            return {"error": str(e), "location": location}

    async def get_unemployment_rate(
        self,
        location: str,
        years: int = 5
    ) -> Dict[str, Any]:
        """
        Get unemployment rate for a location.

        Args:
            location: Location name
            years: Number of years of historical data

        Returns:
            Unemployment rate data with time series
        """
        try:
            # Resolve location to FIPS
            resolved = self.fips_resolver.resolve_location(location)

            if not resolved:
                return {"error": f"Could not resolve location: {location}"}

            state_fips = resolved["state_fips"]
            county_fips = resolved.get("county_fips")

            # Get BLS area code
            area_code = self.bls_client.get_area_code_from_fips(state_fips, county_fips)

            # Fetch unemployment data
            data = await self.bls_client.get_unemployment_rate(area_code, years=years)

            # Add location context
            result = {
                "location": resolved["full_name"],
                "fips_code": resolved["fips_code"],
                "geography_type": resolved["geography_type"],
                **data
            }

            logger.info(f"Successfully fetched unemployment rate for {location}")
            return result

        except Exception as e:
            logger.error(f"Error fetching unemployment rate for {location}: {e}")
            return {"error": str(e), "location": location}
