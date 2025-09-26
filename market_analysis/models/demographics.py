"""
Data models for demographic information.
"""
# we don't need to validate using pydantic like with C-30 because this is simple data compared to the C-30 model
# @dataclass is a simple way to create a class without needing to define magic methods

from dataclasses import dataclass
from typing import Optional, Dict, Any
from enum import Enum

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
    
    def to_dict(self) -> Dict[str, Optional[int]]:
        """Convert to dictionary format."""
        return {"acs_5yr": self.acs_5yr, "acs_1yr": self.acs_1yr}

@dataclass
class PopulationData:
    """Population demographic data structure."""
    total: EstimateData
    age_distribution: Dict[str, EstimateData]
    gender: Dict[str, EstimateData]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            "total": self.total.to_dict(),
            "age_distribution": {
                age_group: data.to_dict()
                for age_group, data in self.age_distribution.items()
            },
            "gender": {
                gender: data.to_dict()
                for gender, data in self.gender.items()
            }
        }

@dataclass
class DemographicProfile:
    """Complete demographic data structure for a geographic area."""
    fips: str
    name: str
    geography_level: str
    population: PopulationData
    race: Dict[str, EstimateData]
    hispanic_origin: Dict[str, EstimateData]
    median_income: EstimateData
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format for API responses."""
        return {
            "fips": self.fips,
            "name": self.name,
            "geography_level": self.geography_level,
            "population": self.population.to_dict(),
            "race": {
                race: data.to_dict()
                for race, data in self.race.items()
            },
            "hispanic_origin": {
                origin: data.to_dict()
                for origin, data in self.hispanic_origin.items()
            },
            "median_income": self.median_income.to_dict()
        }
