"""
State management for the Market Analysis Agent.
"""

from typing import List, Dict, Any, Optional, TypedDict
from dataclasses import dataclass

class AgentState(TypedDict):
    """State for the market analysis agent."""
    
    # Input
    user_query: str
    
    # Parsed query information
    locations: List[str]  # Counties, states, or regions to analyze
    analysis_requirements: List[str]  # What data/insights are needed
    context: str  # Business context or objectives
    
    # Gathered data
    demographic_data: Dict[str, Any]  # Raw demographic data for locations
    
    # Analysis results
    insights: List[str]  # Patterns, trends, observations
    key_findings: List[str]  # Most important discoveries
    
    # Final output
    report: str  # Business recommendations and report
    
    # Metadata
    errors: List[str]  # Any errors encountered
    processing_notes: List[str]  # Notes about processing steps

@dataclass
class LocationInfo:
    """Information about a parsed location."""
    name: str
    type: str  # 'county', 'state', 'national'
    fips_code: Optional[str] = None
    
@dataclass
class AnalysisRequirement:
    """Represents what type of analysis is needed."""
    category: str  # 'population', 'demographics', 'income', 'age', 'race'
    specific_metric: Optional[str] = None
    comparison_type: Optional[str] = None  # 'trend', 'comparison', 'distribution'
