"""
Census County Business Patterns (CBP) API client.
Provides access to business establishment and employment data by industry.
"""

import os
import logging
from typing import Dict, Any, List, Optional
import httpx

logger = logging.getLogger(__name__)


class CBPClient:
    """Client for Census County Business Patterns API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize CBP API client.

        Args:
            api_key: Census API key. If not provided, reads from CENSUS_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("CENSUS_API_KEY")
        if not self.api_key:
            raise ValueError("CENSUS_API_KEY not found in environment variables")

        self.base_url = "https://api.census.gov/data"
        self.timeout = 30.0

    async def get_county_business_patterns(
        self,
        state_fips: str,
        county_fips: Optional[str] = None,
        year: int = 2021,
        naics_code: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get County Business Patterns data.

        Args:
            state_fips: 2-digit state FIPS code
            county_fips: 3-digit county FIPS code (optional, for county-level data)
            year: Data year (2017-2021 available, default 2021)
            naics_code: NAICS industry code (2-6 digits, optional for all industries)

        Returns:
            Business patterns data including establishments, employment, payroll

        Common Variables:
            - ESTAB: Number of establishments
            - EMP: Mid-March employment
            - PAYANN: Annual payroll ($1,000)
            - NAICS2017: NAICS code
            - GEO_ID: Geographic identifier
        """
        # Build the API URL
        url = f"{self.base_url}/{year}/cbp"

        # Define variables to fetch
        variables = [
            "NAME",
            "ESTAB",        # Number of establishments
            "EMP",          # Employment
            "PAYANN",       # Annual payroll
            "NAICS2017",    # Industry code
            "NAICS2017_LABEL"  # Industry name
        ]

        params = {
            "get": ",".join(variables),
            "key": self.api_key
        }

        # Set geography
        if county_fips:
            params["for"] = f"county:{county_fips}"
            params["in"] = f"state:{state_fips}"
        else:
            params["for"] = f"state:{state_fips}"

        # Filter by NAICS if provided
        if naics_code:
            params["NAICS2017"] = naics_code

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()

                return self._process_cbp_data(data, year)

        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching CBP data: {e}")
            raise
        except Exception as e:
            logger.error(f"Error fetching CBP data: {e}")
            raise

    async def get_industry_breakdown(
        self,
        state_fips: str,
        county_fips: Optional[str] = None,
        year: int = 2021,
        naics_level: int = 2
    ) -> Dict[str, Any]:
        """
        Get business data by industry sector.

        Args:
            state_fips: 2-digit state FIPS code
            county_fips: 3-digit county FIPS code (optional)
            year: Data year
            naics_level: NAICS code level (2=sector, 3=subsector, 4-6=detailed)

        Returns:
            Industry breakdown with establishments, employment, and payroll by sector

        NAICS Levels:
            - 2 digits: Sector (e.g., 62 = Health Care)
            - 3 digits: Subsector (e.g., 621 = Ambulatory Health Care)
            - 4 digits: Industry Group
            - 5-6 digits: Detailed Industries
        """
        data = await self.get_county_business_patterns(
            state_fips=state_fips,
            county_fips=county_fips,
            year=year
        )

        # Filter to specified NAICS level
        filtered_industries = []
        for industry in data.get("industries", []):
            naics = industry.get("naics_code", "")
            # Remove any non-digit characters
            naics = "".join(c for c in naics if c.isdigit())

            if len(naics) == naics_level:
                filtered_industries.append(industry)

        return {
            "geography": data.get("geography", {}),
            "year": year,
            "naics_level": naics_level,
            "industries": filtered_industries,
            "total_establishments": sum(ind.get("establishments", 0) for ind in filtered_industries),
            "total_employment": sum(ind.get("employment", 0) for ind in filtered_industries),
            "total_payroll": sum(ind.get("annual_payroll", 0) for ind in filtered_industries)
        }

    async def get_top_industries(
        self,
        state_fips: str,
        county_fips: Optional[str] = None,
        year: int = 2021,
        top_n: int = 10,
        sort_by: str = "employment"
    ) -> Dict[str, Any]:
        """
        Get top N industries by employment or establishments.

        Args:
            state_fips: 2-digit state FIPS code
            county_fips: 3-digit county FIPS code (optional)
            year: Data year
            top_n: Number of top industries to return
            sort_by: Sort metric ('employment', 'establishments', or 'payroll')

        Returns:
            Top industries ranked by the specified metric
        """
        data = await self.get_industry_breakdown(
            state_fips=state_fips,
            county_fips=county_fips,
            year=year,
            naics_level=2
        )

        # Sort industries
        sort_key_map = {
            "employment": "employment",
            "establishments": "establishments",
            "payroll": "annual_payroll"
        }

        sort_key = sort_key_map.get(sort_by, "employment")
        sorted_industries = sorted(
            data["industries"],
            key=lambda x: x.get(sort_key, 0),
            reverse=True
        )

        return {
            "geography": data.get("geography", {}),
            "year": year,
            "sort_by": sort_by,
            "top_industries": sorted_industries[:top_n],
            "total_establishments": data["total_establishments"],
            "total_employment": data["total_employment"],
            "total_payroll": data["total_payroll"]
        }

    def _process_cbp_data(self, raw_data: List[List], year: int) -> Dict[str, Any]:
        """Process raw CBP data into structured format."""
        try:
            if not raw_data or len(raw_data) < 2:
                return {"error": "No data returned"}

            headers = raw_data[0]
            rows = raw_data[1:]

            # Map headers to indices
            header_map = {header: i for i, header in enumerate(headers)}

            # Extract geography info from first row
            first_row = rows[0] if rows else []
            geography = {
                "name": first_row[header_map.get("NAME", 0)] if "NAME" in header_map else "Unknown",
                "state_fips": first_row[header_map.get("state", -1)] if "state" in header_map else "",
                "county_fips": first_row[header_map.get("county", -1)] if "county" in header_map else ""
            }

            # Process industries
            industries = []
            for row in rows:
                try:
                    industry = {
                        "naics_code": row[header_map.get("NAICS2017", 0)],
                        "naics_label": row[header_map.get("NAICS2017_LABEL", 1)],
                        "establishments": int(row[header_map.get("ESTAB", 2)]) if row[header_map.get("ESTAB", 2)] not in ["", "N", "D", "S"] else 0,
                        "employment": int(row[header_map.get("EMP", 3)]) if row[header_map.get("EMP", 3)] not in ["", "N", "D", "S"] else 0,
                        "annual_payroll": int(row[header_map.get("PAYANN", 4)]) if row[header_map.get("PAYANN", 4)] not in ["", "N", "D", "S"] else 0
                    }
                    industries.append(industry)
                except (ValueError, IndexError) as e:
                    logger.warning(f"Error processing row: {e}")
                    continue

            # Calculate totals
            total_establishments = sum(ind["establishments"] for ind in industries)
            total_employment = sum(ind["employment"] for ind in industries)
            total_payroll = sum(ind["annual_payroll"] for ind in industries)

            return {
                "geography": geography,
                "year": year,
                "industries": industries,
                "total_establishments": total_establishments,
                "total_employment": total_employment,
                "total_payroll": total_payroll,
                "industry_count": len(industries)
            }

        except (KeyError, IndexError, ValueError) as e:
            logger.error(f"Error processing CBP data: {e}")
            return {"error": str(e)}
