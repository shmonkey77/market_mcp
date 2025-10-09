"""
Service for discovering datasets on data.gov.
Provides intelligent routing and search capabilities for unfamiliar data topics.
"""

import logging
from typing import Dict, Any, Optional, List

from market_analysis.clients.datagov_client import DataGovClient

logger = logging.getLogger(__name__)


class DiscoveryService:
    """Service for discovering and searching datasets on data.gov."""

    def __init__(self):
        """Initialize discovery service with data.gov client."""
        self.datagov_client = DataGovClient()

    async def search_datasets(
        self,
        query: str,
        location: Optional[str] = None,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Search data.gov for datasets matching query and location.

        Args:
            query: Search query (e.g., "agriculture", "federal contracts", "crime statistics")
            location: Optional location filter (e.g., "Fresno County", "California")
            max_results: Maximum number of results to return (default: 10)

        Returns:
            Search results with dataset metadata including:
            - total_count: Total matching datasets
            - datasets: List of dataset summaries with titles, descriptions, URLs
            - summary: Human-readable summary of findings
        """
        try:
            # Execute search
            results = await self.datagov_client.search_datasets(
                query=query,
                location=location,
                rows=max_results
            )

            # Check for errors
            if "error" in results:
                return {
                    "success": False,
                    "error": results["error"],
                    "query": query,
                    "location": location,
                    "total_count": 0,
                    "datasets": []
                }

            # Add human-readable summary
            summary = self._generate_summary(results)
            results["summary"] = summary

            logger.info(f"Found {results['total_count']} datasets for query: {query}")
            return results

        except Exception as e:
            logger.error(f"Error in discovery search: {e}")
            return {
                "success": False,
                "error": str(e),
                "query": query,
                "location": location,
                "total_count": 0,
                "datasets": []
            }

    def _generate_summary(self, results: Dict[str, Any]) -> str:
        """
        Generate a human-readable summary of search results.

        Args:
            results: Search results from data.gov

        Returns:
            Summary string describing the findings
        """
        total = results.get("total_count", 0)
        returned = results.get("returned_count", 0)
        query = results.get("query", "your query")
        location = results.get("location")

        if total == 0:
            if location:
                return f"No datasets found for '{query}' in {location}."
            return f"No datasets found for '{query}'."

        # Build summary
        location_text = f" related to {location}" if location else ""
        summary = f"Found {total} dataset{'s' if total != 1 else ''} for '{query}'{location_text}."

        if returned < total:
            summary += f" Showing top {returned} results."

        # Add info about API availability
        datasets = results.get("datasets", [])
        api_datasets = [d for d in datasets if d.get("has_api")]
        if api_datasets:
            summary += f" {len(api_datasets)} dataset{'s' if len(api_datasets) != 1 else ''} ha{'ve' if len(api_datasets) != 1 else 's'} API access."

        return summary

    async def get_dataset_info(self, dataset_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific dataset.

        Args:
            dataset_id: Dataset identifier

        Returns:
            Detailed dataset metadata
        """
        try:
            details = await self.datagov_client.get_dataset_details(dataset_id)

            if "error" in details:
                return {
                    "success": False,
                    "error": details["error"],
                    "dataset_id": dataset_id
                }

            return {
                "success": True,
                "dataset": details
            }

        except Exception as e:
            logger.error(f"Error fetching dataset info: {e}")
            return {
                "success": False,
                "error": str(e),
                "dataset_id": dataset_id
            }

    def should_search_datagov(self, query: str) -> bool:
        """
        Determine if a query should trigger data.gov search.

        This helps the agent decide whether to use core data sources
        (Census, BLS, CBP) or search data.gov for additional datasets.

        Args:
            query: User's query string

        Returns:
            True if query indicates need for data.gov search

        Decision logic:
        - IF query asks "what data" or "what datasets" -> search data.gov
        - IF query mentions unfamiliar topics (not demographics/employment/business) -> search data.gov
        - IF query explicitly asks for specific core data -> use core APIs
        """
        query_lower = query.lower()

        # Explicit discovery queries
        discovery_keywords = [
            "what data",
            "what datasets",
            "available data",
            "find data",
            "search for",
            "data about",
            "datasets about",
            "what information"
        ]

        if any(keyword in query_lower for keyword in discovery_keywords):
            return True

        # Core data topics (handled by existing tools)
        core_topics = [
            "demographics", "population", "age", "gender", "race", "ethnicity",
            "income", "median income", "household income",
            "employment", "unemployment", "labor force", "jobs",
            "business", "businesses", "establishments", "industry", "industries",
            "naics", "payroll"
        ]

        # If query is clearly about core topics only, don't search data.gov
        has_core_topic = any(topic in query_lower for topic in core_topics)

        # If query has core topics AND no discovery keywords, use core APIs
        if has_core_topic and not any(keyword in query_lower for keyword in discovery_keywords):
            return False

        # For unfamiliar topics or mixed queries, search data.gov
        unfamiliar_topics = [
            "agriculture", "farming", "crops", "livestock",
            "federal contracts", "contracts", "procurement",
            "crime", "safety", "police",
            "education", "schools",
            "health", "healthcare", "hospitals",
            "environment", "pollution", "emissions",
            "transportation", "roads", "traffic",
            "housing", "real estate",
            "energy", "utilities"
        ]

        if any(topic in query_lower for topic in unfamiliar_topics):
            return True

        # Default: don't search data.gov for simple queries
        return False
