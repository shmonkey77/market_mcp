"""
FIPS code resolution utilities.
"""

import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class FIPSResolver:
    """Handles FIPS code resolution and caching."""
    
    def __init__(self):
        self._fips_cache: Dict[str, str] = {}
        self._county_cache: Dict[str, Dict[str, str]] = {}
        self._state_fips_map = {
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
    
    def load_county_mapping(self, county_data: list) -> None:
        """
        Load county FIPS mapping from Census API data.
        
        Args:
            county_data: Raw county data from Census API
        """
        if not county_data or len(county_data) < 2:
            raise ValueError("Invalid county data received")
        
        headers = county_data[0]
        name_idx = headers.index("NAME")
        state_idx = headers.index("state")
        county_idx = headers.index("county")
        
        for row in county_data[1:]:
            county_name = row[name_idx]
            state_fips = row[state_idx]
            county_fips = row[county_idx]
            full_fips = f"{state_fips}{county_fips}"
            
            # storing different formats for lookup
            self._fips_cache[county_name.lower()] = full_fips

            # caching by state for efficient lookups
            if state_fips not in self._county_cache:
                self._county_cache[state_fips] = {}
            self._county_cache[state_fips][county_name.lower()] = full_fips
        
        logger.info(f"Loaded FIPS mapping for {len(self._fips_cache)} counties")
    
    def resolve_county_fips(self, location: str) -> Optional[str]:
        """
        Resolve a county location to its FIPS code.
        
        Args:
            location: County name or FIPS code
            
        Returns:
            5-digit FIPS code if found, None otherwise
        """
        location_lower = location.lower().strip()
        
        # Check if it's already a FIPS code
        if location_lower.isdigit() and len(location_lower) == 5:
            return location_lower
        
        # look it up in the cache
        return self._fips_cache.get(location_lower)
    
    def resolve_state_fips(self, state: str) -> Optional[str]:
        """
        Resolve a state name to its FIPS code.
        
        Args:
            state: State name or 2-digit FIPS code
            
        Returns:
            2-digit state FIPS code if found, None otherwise
        """
        state_lower = state.lower().strip()
        
        # Check if it's already a FIPS code
        if state_lower.isdigit() and len(state_lower) == 2:
            return state_lower
        
        # Lookup in state mapping
        return self._state_fips_map.get(state_lower)
