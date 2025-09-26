"""
Data processing utilities for Census ACS data.
"""

import logging
from typing import List, Dict, Any, Optional
from models.demographics import EstimateData, PopulationData, DemographicProfile, GeographyLevel

logger = logging.getLogger(__name__)

class DataProcessor:
    """Processes raw Census API data into structured demographic profiles."""
    
    @staticmethod
    def safe_int(value: str) -> Optional[int]:
        """Safely convert string to integer, handling Census null values."""
        if value in [None, "", "-", "null"]:
            return None
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return None
    
    @staticmethod
    def process_raw_data(data_rows: List[List[str]]) -> Optional[Dict[str, Any]]:
        """
        Process raw Census API data rows into a dictionary.
        
        Args:
            data_rows: Raw data from Census API [headers, values]
            
        Returns:
            Dictionary mapping variable codes to values
        """
        if not data_rows or len(data_rows) < 2:
            return None
        
        headers = data_rows[0]
        row = data_rows[1]
        
        result = {}
        for i, header in enumerate(headers):
            if i < len(row):
                result[header] = DataProcessor.safe_int(row[i]) if header != "NAME" else row[i]
        return result
    
    @staticmethod
    def calculate_age_group(
        male_vars: List[str], 
        female_vars: List[str], 
        data_5yr: Dict[str, Any], 
        data_1yr: Dict[str, Any]
    ) -> EstimateData:
        """
        Calculate age group totals from male and female variable codes.
        
        Args:
            male_vars: List of male age variable codes
            female_vars: List of female age variable codes
            data_5yr: 5-year ACS data dictionary
            data_1yr: 1-year ACS data dictionary
            
        Returns:
            EstimateData with 5-year and 1-year totals
        """
        val_5yr = None
        val_1yr = None
        
        if data_5yr:
            male_sum = sum(data_5yr.get(var, 0) or 0 for var in male_vars)
            female_sum = sum(data_5yr.get(var, 0) or 0 for var in female_vars)
            val_5yr = male_sum + female_sum if male_sum or female_sum else None
            
        if data_1yr:
            male_sum = sum(data_1yr.get(var, 0) or 0 for var in male_vars)
            female_sum = sum(data_1yr.get(var, 0) or 0 for var in female_vars)
            val_1yr = male_sum + female_sum if male_sum or female_sum else None
            
        return EstimateData(acs_5yr=val_5yr, acs_1yr=val_1yr)
    
    @staticmethod
    def build_demographic_profile(
        processed_5yr: Optional[Dict[str, Any]],
        processed_1yr: Optional[Dict[str, Any]],
        fips_code: str,
        geography_level: GeographyLevel
    ) -> DemographicProfile:
        """
        Build a complete demographic profile from processed Census data.
        
        Args:
            processed_5yr: Processed 5-year ACS data
            processed_1yr: Processed 1-year ACS data
            fips_code: Geographic FIPS code
            geography_level: Level of geography
            
        Returns:
            Complete DemographicProfile object
        """
        # Use 5yr data as primary, 1yr as secondary
        primary_data = processed_5yr or processed_1yr
        if not primary_data:
            raise ValueError(f"No data available for FIPS {fips_code}")
        
        # Build population data
        population = PopulationData(
            total=EstimateData(
                acs_5yr=processed_5yr.get("B01003_001E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B01003_001E") if processed_1yr else None
            ),
            age_distribution={
                "0-14": DataProcessor.calculate_age_group(
                    ["B01001_003E", "B01001_004E", "B01001_005E", "B01001_006E"],
                    ["B01001_027E", "B01001_028E", "B01001_029E", "B01001_030E"],
                    processed_5yr or {}, processed_1yr or {}
                ),
                "15-24": DataProcessor.calculate_age_group(
                    ["B01001_007E", "B01001_008E", "B01001_009E", "B01001_010E"],
                    ["B01001_031E", "B01001_032E", "B01001_033E", "B01001_034E"],
                    processed_5yr or {}, processed_1yr or {}
                ),
                "25-44": DataProcessor.calculate_age_group(
                    ["B01001_011E", "B01001_012E", "B01001_013E", "B01001_014E"],
                    ["B01001_035E", "B01001_036E", "B01001_037E", "B01001_038E"],
                    processed_5yr or {}, processed_1yr or {}
                ),
                "45-64": DataProcessor.calculate_age_group(
                    ["B01001_015E", "B01001_016E", "B01001_017E", "B01001_018E"],
                    ["B01001_039E", "B01001_040E", "B01001_041E", "B01001_042E"],
                    processed_5yr or {}, processed_1yr or {}
                ),
                "65+": DataProcessor.calculate_age_group(
                    ["B01001_019E", "B01001_020E", "B01001_021E", "B01001_022E"],
                    ["B01001_043E", "B01001_044E", "B01001_045E", "B01001_046E"],
                    processed_5yr or {}, processed_1yr or {}
                )
            },
            gender={
                "male": EstimateData(
                    acs_5yr=processed_5yr.get("B01001_002E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B01001_002E") if processed_1yr else None
                ),
                "female": EstimateData(
                    acs_5yr=processed_5yr.get("B01001_026E") if processed_5yr else None,
                    acs_1yr=processed_1yr.get("B01001_026E") if processed_1yr else None
                )
            }
        )
        
        # Build race data
        race = {
            "white": EstimateData(
                acs_5yr=processed_5yr.get("B02001_002E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B02001_002E") if processed_1yr else None
            ),
            "black": EstimateData(
                acs_5yr=processed_5yr.get("B02001_003E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B02001_003E") if processed_1yr else None
            ),
            "asian": EstimateData(
                acs_5yr=processed_5yr.get("B02001_005E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B02001_005E") if processed_1yr else None
            ),
            "other": EstimateData(
                acs_5yr=processed_5yr.get("B02001_008E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B02001_008E") if processed_1yr else None
            )
        }
        
        # Build Hispanic origin data
        hispanic_origin = {
            "non_hispanic": EstimateData(
                acs_5yr=processed_5yr.get("B03003_002E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B03003_002E") if processed_1yr else None
            ),
            "hispanic": EstimateData(
                acs_5yr=processed_5yr.get("B03003_003E") if processed_5yr else None,
                acs_1yr=processed_1yr.get("B03003_003E") if processed_1yr else None
            )
        }
        
        # Build median income data
        median_income = EstimateData(
            acs_5yr=processed_5yr.get("B19013_001E") if processed_5yr else None,
            acs_1yr=processed_1yr.get("B19013_001E") if processed_1yr else None
        )
        
        return DemographicProfile(
            fips=fips_code,
            name=primary_data.get("NAME", f"FIPS {fips_code}"),
            geography_level=geography_level.value,
            population=population,
            race=race,
            hispanic_origin=hispanic_origin,
            median_income=median_income
        )
