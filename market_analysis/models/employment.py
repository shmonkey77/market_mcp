"""
Data models for employment and business data (BLS and CBP).
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class TimeSeriesPoint(BaseModel):
    """Single data point in a time series."""
    year: int
    period: str
    period_name: str
    value: float


class EmploymentSeries(BaseModel):
    """Employment time series data."""
    series_id: str
    latest_value: float
    latest_period: str
    unit: str
    time_series: List[TimeSeriesPoint]


class EmploymentData(BaseModel):
    """Comprehensive employment data from BLS."""
    labor_force: EmploymentSeries
    employed: EmploymentSeries
    unemployed: EmploymentSeries
    unemployment_rate: EmploymentSeries


class IndustryData(BaseModel):
    """Business data for a single industry."""
    naics_code: str = Field(description="NAICS industry code")
    naics_label: str = Field(description="Industry name/description")
    establishments: int = Field(description="Number of business establishments")
    employment: int = Field(description="Number of employees")
    annual_payroll: int = Field(description="Annual payroll in thousands of dollars")


class BusinessPatternsData(BaseModel):
    """County Business Patterns data."""
    geography: dict = Field(description="Geographic information")
    year: int = Field(description="Data year")
    industries: List[IndustryData] = Field(description="Industry breakdown")
    total_establishments: int = Field(description="Total number of establishments")
    total_employment: int = Field(description="Total employment")
    total_payroll: int = Field(description="Total annual payroll ($1,000)")
    industry_count: int = Field(description="Number of industries")


class TopIndustriesData(BaseModel):
    """Top industries ranked by a metric."""
    geography: dict
    year: int
    sort_by: str = Field(description="Metric used for sorting")
    top_industries: List[IndustryData]
    total_establishments: int
    total_employment: int
    total_payroll: int
