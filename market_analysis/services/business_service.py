"""
Service for business patterns data from Census County Business Patterns.
"""

import logging
from typing import Dict, Any, Optional

from market_analysis.clients.cbp_client import CBPClient
from market_analysis.utils.fips_resolver import FIPSResolver

logger = logging.getLogger(__name__)


class BusinessService:
    """Service for fetching and processing Census CBP business data."""

    def __init__(self):
        """Initialize business service with CBP client."""
        self.cbp_client = CBPClient()
        self.fips_resolver = FIPSResolver()

    async def get_business_patterns(
        self,
        location: str,
        year: int = 2021,
        naics_code: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get County Business Patterns data for a location.

        Args:
            location: Location name (e.g., "Santa Clara County, California")
            year: Data year (2017-2021 available)
            naics_code: Optional NAICS industry code for filtering

        Returns:
            Business patterns data with establishments, employment, and payroll
        """
        try:
            # Resolve location to FIPS
            resolved = self.fips_resolver.resolve_location(location)

            if not resolved:
                return {"error": f"Could not resolve location: {location}"}

            state_fips = resolved["state_fips"]
            county_fips = resolved.get("county_fips")

            # Fetch business patterns data
            data = await self.cbp_client.get_county_business_patterns(
                state_fips=state_fips,
                county_fips=county_fips,
                year=year,
                naics_code=naics_code
            )

            # Add location context
            if "error" not in data:
                data["location"] = resolved["full_name"]
                data["fips_code"] = resolved["fips_code"]

            logger.info(f"Successfully fetched business patterns for {location}")
            return data

        except Exception as e:
            logger.error(f"Error fetching business patterns for {location}: {e}")
            return {"error": str(e), "location": location}

    async def get_industry_breakdown(
        self,
        location: str,
        year: int = 2021,
        naics_level: int = 2
    ) -> Dict[str, Any]:
        """
        Get business data broken down by industry sector.

        Args:
            location: Location name
            year: Data year
            naics_level: NAICS detail level (2=sector, 3=subsector, etc.)

        Returns:
            Industry breakdown with top sectors
        """
        try:
            # Resolve location to FIPS
            resolved = self.fips_resolver.resolve_location(location)

            if not resolved:
                return {"error": f"Could not resolve location: {location}"}

            state_fips = resolved["state_fips"]
            county_fips = resolved.get("county_fips")

            # Fetch industry breakdown
            data = await self.cbp_client.get_industry_breakdown(
                state_fips=state_fips,
                county_fips=county_fips,
                year=year,
                naics_level=naics_level
            )

            # Add location context
            if "error" not in data:
                data["location"] = resolved["full_name"]
                data["fips_code"] = resolved["fips_code"]

            logger.info(f"Successfully fetched industry breakdown for {location}")
            return data

        except Exception as e:
            logger.error(f"Error fetching industry breakdown for {location}: {e}")
            return {"error": str(e), "location": location}

    async def get_top_industries(
        self,
        location: str,
        year: int = 2021,
        top_n: int = 10,
        sort_by: str = "employment"
    ) -> Dict[str, Any]:
        """
        Get top N industries for a location.

        Args:
            location: Location name
            year: Data year
            top_n: Number of top industries to return
            sort_by: Sort metric ('employment', 'establishments', or 'payroll')

        Returns:
            Top industries ranked by the specified metric
        """
        try:
            # Resolve location to FIPS
            resolved = self.fips_resolver.resolve_location(location)

            if not resolved:
                return {"error": f"Could not resolve location: {location}"}

            state_fips = resolved["state_fips"]
            county_fips = resolved.get("county_fips")

            # Fetch top industries
            data = await self.cbp_client.get_top_industries(
                state_fips=state_fips,
                county_fips=county_fips,
                year=year,
                top_n=top_n,
                sort_by=sort_by
            )

            # Add location context
            if "error" not in data:
                data["location"] = resolved["full_name"]
                data["fips_code"] = resolved["fips_code"]

            logger.info(f"Successfully fetched top {top_n} industries for {location}")
            return data

        except Exception as e:
            logger.error(f"Error fetching top industries for {location}: {e}")
            return {"error": str(e), "location": location}
