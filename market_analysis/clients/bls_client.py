"""
Bureau of Labor Statistics (BLS) API client.
Provides access to employment, unemployment, and wage data.
"""

import os
import logging
from typing import Dict, Any, List, Optional
import httpx
from datetime import datetime

logger = logging.getLogger(__name__)


class BLSClient:
    """Client for Bureau of Labor Statistics API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize BLS API client.

        Args:
            api_key: BLS API key. If not provided, reads from BLS_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("BLS_API_KEY")
        if not self.api_key:
            raise ValueError("BLS_API_KEY not found in environment variables")

        self.base_url = "https://api.bls.gov/publicAPI/v2"
        self.timeout = 30.0

    async def get_series_data(
        self,
        series_ids: List[str],
        start_year: Optional[int] = None,
        end_year: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get data for one or more BLS series.

        Args:
            series_ids: List of BLS series IDs (e.g., ['LAUCN060010000000003'])
            start_year: Start year for data (default: current year - 10)
            end_year: End year for data (default: current year)

        Returns:
            Dictionary with series data

        Common Series ID Prefixes:
            - LAU: Local Area Unemployment Statistics
            - SM: State and Metro Area Employment
            - EN: QCEW Employment and Wages
        """
        if not start_year:
            start_year = datetime.now().year - 10
        if not end_year:
            end_year = datetime.now().year

        payload = {
            "seriesid": series_ids,
            "startyear": str(start_year),
            "endyear": str(end_year),
            "registrationkey": self.api_key
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/timeseries/data/",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()

                if data.get("status") != "REQUEST_SUCCEEDED":
                    error_msg = data.get("message", ["Unknown error"])[0]
                    raise Exception(f"BLS API error: {error_msg}")

                return data

        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching BLS data: {e}")
            raise
        except Exception as e:
            logger.error(f"Error fetching BLS series data: {e}")
            raise

    async def get_unemployment_rate(
        self,
        area_code: str,
        years: int = 5
    ) -> Dict[str, Any]:
        """
        Get unemployment rate for an area.

        Args:
            area_code: BLS area code (e.g., 'ST0600000000000' for CA, 'CN0600850000000' for Santa Clara)
            years: Number of years of historical data

        Returns:
            Unemployment rate data with time series

        Area Code Format:
            - State: ST{FIPS}0000000000
            - County: CN{STATEFIPS}{COUNTYFIPS}0000000
        """
        # Construct unemployment rate series ID
        # Format: LAU + area_code + measure_code (3=unemployment rate)
        series_id = f"LAU{area_code}3"

        current_year = datetime.now().year
        start_year = current_year - years

        data = await self.get_series_data(
            [series_id],
            start_year=start_year,
            end_year=current_year
        )

        return self._process_unemployment_data(data)

    async def get_employment_data(
        self,
        area_code: str,
        years: int = 5
    ) -> Dict[str, Any]:
        """
        Get employment statistics for an area.

        Args:
            area_code: BLS area code
            years: Number of years of historical data

        Returns:
            Employment data including labor force, employed, and unemployed
        """
        # Get multiple series: labor force (6), employed (5), unemployed (4), unemployment rate (3)
        series_ids = [
            f"LAU{area_code}6",  # Labor force
            f"LAU{area_code}5",  # Employed
            f"LAU{area_code}4",  # Unemployed
            f"LAU{area_code}3"   # Unemployment rate
        ]

        current_year = datetime.now().year
        start_year = current_year - years

        data = await self.get_series_data(
            series_ids,
            start_year=start_year,
            end_year=current_year
        )

        return self._process_employment_data(data)

    def _process_unemployment_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process raw unemployment data into structured format."""
        try:
            series = raw_data["Results"]["series"][0]
            data_points = series["data"]

            # Get latest value
            latest = data_points[0] if data_points else {}

            # Build time series
            time_series = [
                {
                    "year": int(point["year"]),
                    "period": point["period"],
                    "period_name": point["periodName"],
                    "value": float(point["value"]),
                    "footnotes": point.get("footnotes", [])
                }
                for point in data_points
            ]

            return {
                "series_id": series["seriesID"],
                "latest_value": float(latest.get("value", 0)),
                "latest_period": f"{latest.get('periodName', '')} {latest.get('year', '')}",
                "time_series": time_series,
                "unit": "percent"
            }

        except (KeyError, IndexError, ValueError) as e:
            logger.error(f"Error processing unemployment data: {e}")
            return {"error": str(e)}

    def _process_employment_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process raw employment data into structured format."""
        try:
            all_series = raw_data["Results"]["series"]

            result = {
                "labor_force": {},
                "employed": {},
                "unemployed": {},
                "unemployment_rate": {}
            }

            for series in all_series:
                series_id = series["seriesID"]
                data_points = series["data"]
                latest = data_points[0] if data_points else {}

                # Determine which measure this is based on last character
                measure_code = series_id[-1]

                time_series = [
                    {
                        "year": int(point["year"]),
                        "period": point["period"],
                        "period_name": point["periodName"],
                        "value": float(point["value"])
                    }
                    for point in data_points
                ]

                series_data = {
                    "series_id": series_id,
                    "latest_value": float(latest.get("value", 0)),
                    "latest_period": f"{latest.get('periodName', '')} {latest.get('year', '')}",
                    "time_series": time_series
                }

                if measure_code == "6":
                    result["labor_force"] = {**series_data, "unit": "persons"}
                elif measure_code == "5":
                    result["employed"] = {**series_data, "unit": "persons"}
                elif measure_code == "4":
                    result["unemployed"] = {**series_data, "unit": "persons"}
                elif measure_code == "3":
                    result["unemployment_rate"] = {**series_data, "unit": "percent"}

            return result

        except (KeyError, IndexError, ValueError) as e:
            logger.error(f"Error processing employment data: {e}")
            return {"error": str(e)}

    def get_area_code_from_fips(self, state_fips: str, county_fips: Optional[str] = None) -> str:
        """
        Convert FIPS codes to BLS area code.

        Args:
            state_fips: 2-digit state FIPS code
            county_fips: 3-digit county FIPS code (optional, for county-level data)

        Returns:
            BLS area code

        Examples:
            - State (CA): get_area_code_from_fips('06') -> 'ST0600000000000'
            - County (Santa Clara): get_area_code_from_fips('06', '085') -> 'CN0608500000000'
        """
        if county_fips:
            # County level: CN + state_fips + county_fips + zeros
            return f"CN{state_fips}{county_fips}0000000"
        else:
            # State level: ST + state_fips + zeros
            return f"ST{state_fips}00000000000"
