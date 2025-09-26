"""
Configuration settings for Market Analysis MCP Server.
"""

import os
from typing import Optional

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

class Config:
    """Configuration settings."""
    
    # Census API settings
    CENSUS_API_BASE: str = os.environ.get("CENSUS_API_BASE", "https://api.census.gov/data")
    CENSUS_API_KEY: Optional[str] = os.environ.get("CENSUS_API_KEY")
    
    # API endpoints
    ACS_1YR_ENDPOINT: str = f"{CENSUS_API_BASE}/2023/acs/acs1"
    ACS_5YR_ENDPOINT: str = f"{CENSUS_API_BASE}/2023/acs/acs5"
    
    # Request settings
    REQUEST_TIMEOUT: float = 60.0
    VARIABLE_CHUNK_SIZE: int = 20
    
    # Logging
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls) -> None:
        """Validate configuration settings."""
        if not cls.CENSUS_API_KEY:
            print("WARNING: No Census API key found - using public access (rate limited)")
