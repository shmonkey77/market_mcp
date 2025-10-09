from typing import List, Dict, Any, Optional, TypedDict
from langgraph.graph import add_messages
from langchain_core.messages import BaseMessage


class MarketAnalysisState(TypedDict):
    """State for the market analysis agent workflow."""

    messages: List[BaseMessage]

    user_query: str

    parsed_locations: List[Dict[str, Any]]

    requested_data_types: List[str]

    # New fields for dynamic analysis
    primary_focus: Optional[str]
    specific_questions: List[str]
    analysis_scope: Optional[str]
    analysis_type: Optional[str]

    # Which specialists should be activated
    active_specialists: List[str]

    # Results from each specialist
    specialist_results: Dict[str, Dict[str, Any]]

    raw_demographic_data: Dict[str, Any]

    analysis_insights: Dict[str, Any]

    final_report: str

    error: Optional[str]
