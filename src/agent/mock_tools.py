"""
Mock MCP client for testing the agent without requiring a real MCP server connection.
Provides realistic demographic data for testing purposes.
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class MockMCPMarketAnalysisClient:
    """Mock MCP client that returns sample demographic data for testing."""
    
    def __init__(self, mcp_server_path: str = None):
        """Initialize mock client."""
        self.mcp_server_path = mcp_server_path
        self._mock_data = self._generate_mock_data()
    
    async def __aenter__(self):
        """Mock async context manager entry."""
        logger.info("Mock MCP client initialized")
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Mock async context manager exit."""
        logger.info("Mock MCP client closed")
    
    def _generate_mock_data(self) -> Dict[str, Dict[str, Any]]:
        """Generate realistic mock demographic data."""
        return {
            "travis county, texas": {
                "location": {
                    "name": "Travis County, Texas",
                    "fips": "48453",
                    "geography_type": "county"
                },
                "population": {
                    "total_population_1yr": 1318814,
                    "total_population_5yr": 1290188,
                    "population_change": "2.2%"
                },
                "age_distribution": {
                    "median_age_1yr": 34.2,
                    "median_age_5yr": 33.8,
                    "under_18": 22.1,
                    "18_to_64": 68.4,
                    "65_and_over": 9.5
                },
                "gender": {
                    "male_percentage": 50.8,
                    "female_percentage": 49.2
                },
                "race_ethnicity": {
                    "white_alone": 48.3,
                    "black_alone": 8.1,
                    "asian_alone": 9.7,
                    "hispanic_latino": 33.9,
                    "other": 8.0
                },
                "income": {
                    "median_household_income_1yr": 78426,
                    "median_household_income_5yr": 75853,
                    "per_capita_income": 45123
                }
            },
            "san francisco county, california": {
                "location": {
                    "name": "San Francisco County, California",
                    "fips": "06075",
                    "geography_type": "county"
                },
                "population": {
                    "total_population_1yr": 808437,
                    "total_population_5yr": 815201,
                    "population_change": "-0.8%"
                },
                "age_distribution": {
                    "median_age_1yr": 38.5,
                    "median_age_5yr": 38.2,
                    "under_18": 13.4,
                    "18_to_64": 75.8,
                    "65_and_over": 10.8
                },
                "gender": {
                    "male_percentage": 52.3,
                    "female_percentage": 47.7
                },
                "race_ethnicity": {
                    "white_alone": 37.2,
                    "black_alone": 5.1,
                    "asian_alone": 36.8,
                    "hispanic_latino": 15.1,
                    "other": 5.8
                },
                "income": {
                    "median_household_income_1yr": 126187,
                    "median_household_income_5yr": 121826,
                    "per_capita_income": 89986
                }
            },
            "los angeles county, california": {
                "location": {
                    "name": "Los Angeles County, California",
                    "fips": "06037",
                    "geography_type": "county"
                },
                "population": {
                    "total_population_1yr": 9663345,
                    "total_population_5yr": 9818605,
                    "population_change": "-1.6%"
                },
                "age_distribution": {
                    "median_age_1yr": 36.2,
                    "median_age_5yr": 36.0,
                    "under_18": 22.8,
                    "18_to_64": 64.7,
                    "65_and_over": 12.5
                },
                "gender": {
                    "male_percentage": 49.8,
                    "female_percentage": 50.2
                },
                "race_ethnicity": {
                    "white_alone": 26.1,
                    "black_alone": 8.3,
                    "asian_alone": 15.7,
                    "hispanic_latino": 48.6,
                    "other": 1.3
                },
                "income": {
                    "median_household_income_1yr": 70372,
                    "median_household_income_5yr": 68044,
                    "per_capita_income": 34260
                }
            },
            "texas": {
                "location": {
                    "name": "Texas",
                    "fips": "48",
                    "geography_type": "state"
                },
                "population": {
                    "total_population_1yr": 30029572,
                    "total_population_5yr": 28995881,
                    "population_change": "3.6%"
                },
                "age_distribution": {
                    "median_age_1yr": 35.5,
                    "median_age_5yr": 35.2,
                    "under_18": 25.5,
                    "18_to_64": 62.3,
                    "65_and_over": 12.2
                },
                "gender": {
                    "male_percentage": 50.3,
                    "female_percentage": 49.7
                },
                "race_ethnicity": {
                    "white_alone": 40.7,
                    "black_alone": 11.8,
                    "asian_alone": 5.4,
                    "hispanic_latino": 39.7,
                    "other": 2.4
                },
                "income": {
                    "median_household_income_1yr": 67321,
                    "median_household_income_5yr": 64034,
                    "per_capita_income": 35284
                }
            },
            "united states": {
                "location": {
                    "name": "United States",
                    "fips": "US",
                    "geography_type": "national"
                },
                "population": {
                    "total_population_1yr": 334914895,
                    "total_population_5yr": 331449281,
                    "population_change": "1.0%"
                },
                "age_distribution": {
                    "median_age_1yr": 38.9,
                    "median_age_5yr": 38.5,
                    "under_18": 20.7,
                    "18_to_64": 61.6,
                    "65_and_over": 17.7
                },
                "gender": {
                    "male_percentage": 49.5,
                    "female_percentage": 50.5
                },
                "race_ethnicity": {
                    "white_alone": 57.8,
                    "black_alone": 12.4,
                    "asian_alone": 6.0,
                    "hispanic_latino": 18.7,
                    "other": 5.1
                },
                "income": {
                    "median_household_income_1yr": 70784,
                    "median_household_income_5yr": 69717,
                    "per_capita_income": 40247
                }
            }
        }
    
    async def get_demographic_profile(
        self,
        location: str,
        geography_level: str = "county",
        include_income: bool = True,
        include_race: bool = True,
        include_age: bool = True,
        include_gender: bool = True
    ) -> Dict[str, Any]:
        """Get mock demographic profile for a location."""
        
        # Normalize location name for lookup
        location_key = location.lower().strip()
        
        # Handle common variations
        if "san francisco" in location_key and "county" not in location_key:
            location_key = "san francisco county, california"
        elif "los angeles" in location_key and "county" not in location_key:
            location_key = "los angeles county, california"
        elif "austin" in location_key or "travis county" in location_key:
            location_key = "travis county, texas"
        elif location_key in ["us", "usa", "america", "united states"]:
            location_key = "united states"
        
        # Get mock data
        if location_key in self._mock_data:
            data = self._mock_data[location_key].copy()
            
            # Filter data based on parameters
            if not include_income and "income" in data:
                del data["income"]
            if not include_race and "race_ethnicity" in data:
                del data["race_ethnicity"]
            if not include_age and "age_distribution" in data:
                del data["age_distribution"]
            if not include_gender and "gender" in data:
                del data["gender"]
            
            logger.info(f"Mock data returned for {location}")
            return data
        else:
            logger.warning(f"No mock data available for {location}")
            return {"error": f"No mock data available for location: {location}"}
    
    async def resolve_location(self, location_query: str) -> Dict[str, Any]:
        """Resolve a location query to standardized format."""
        
        location_lower = location_query.lower().strip()
        
        # Mock location resolution
        if "san francisco" in location_lower:
            return {
                "input_location": location_query,
                "resolved": True,
                "geography_type": "county",
                "fips_code": "06075",
                "state_fips": "06",
                "county_fips": "075",
                "full_name": "San Francisco County, California"
            }
        elif "los angeles" in location_lower:
            return {
                "input_location": location_query,
                "resolved": True,
                "geography_type": "county",
                "fips_code": "06037",
                "state_fips": "06",
                "county_fips": "037",
                "full_name": "Los Angeles County, California"
            }
        elif "austin" in location_lower or "travis" in location_lower:
            return {
                "input_location": location_query,
                "resolved": True,
                "geography_type": "county",
                "fips_code": "48453",
                "state_fips": "48",
                "county_fips": "453",
                "full_name": "Travis County, Texas"
            }
        elif "texas" in location_lower:
            return {
                "input_location": location_query,
                "resolved": True,
                "geography_type": "state",
                "fips_code": "48",
                "full_name": "Texas"
            }
        elif location_lower in ["us", "usa", "america", "united states"]:
            return {
                "input_location": location_query,
                "resolved": True,
                "geography_type": "national",
                "fips_code": "US",
                "full_name": "United States"
            }
        else:
            return {
                "input_location": location_query,
                "resolved": False,
                "error": f"Could not resolve location '{location_query}' in mock data"
            }
    
    async def get_locations_list(
        self,
        geography_level: str = "county",
        state: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get available locations list."""
        
        if geography_level == "county":
            locations = [
                {"name": "Travis County, Texas", "fips": "48453"},
                {"name": "San Francisco County, California", "fips": "06075"},
                {"name": "Los Angeles County, California", "fips": "06037"}
            ]
            return {
                "geography_type": "county",
                "state_filter": state,
                "locations": locations
            }
        elif geography_level == "state":
            locations = [
                {"name": "Texas", "fips": "48"},
                {"name": "California", "fips": "06"}
            ]
            return {
                "geography_type": "state",
                "locations": locations
            }
        else:
            return {"error": f"Invalid geography_type: {geography_level}"}
