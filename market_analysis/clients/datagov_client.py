"""
Data.gov CKAN API client.
Provides access to the data.gov catalog for discovering datasets.
"""

import logging
from typing import Dict, Any, List, Optional
import httpx

logger = logging.getLogger(__name__)


class DataGovClient:
    """Client for Data.gov CKAN API."""

    def __init__(self):
        """Initialize Data.gov API client."""
        self.base_url = "https://catalog.data.gov/api/3/action"
        self.timeout = 5.0  # 5 second timeout as specified

    async def search_datasets(
        self,
        query: str,
        location: Optional[str] = None,
        rows: int = 10,
        start: int = 0
    ) -> Dict[str, Any]:
        """
        Search data.gov catalog for datasets.

        Args:
            query: Search query string (e.g., "agriculture", "federal contracts")
            location: Optional location filter (e.g., "Fresno County", "California")
            rows: Number of results to return (default: 10, max: 100)
            start: Starting offset for pagination (default: 0)

        Returns:
            Dictionary containing:
            - total_count: Total number of matching datasets
            - datasets: List of dataset metadata
            - query_info: Information about the query

        Raises:
            httpx.HTTPError: If the API request fails
            TimeoutException: If request exceeds 5 seconds
        """
        try:
            # Build search query
            search_query = query
            if location:
                # Add location to query for better filtering
                search_query = f"{query} {location}"

            params = {
                "q": search_query,
                "rows": min(rows, 100),  # Cap at 100
                "start": start
            }

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/package_search",
                    params=params
                )
                response.raise_for_status()
                data = response.json()

                if not data.get("success"):
                    error_msg = data.get("error", {}).get("message", "Unknown error")
                    raise Exception(f"Data.gov API error: {error_msg}")

                return self._process_search_results(data, query, location)

        except httpx.TimeoutException:
            logger.error(f"Timeout searching data.gov for: {query}")
            return {
                "error": "Request timed out after 5 seconds",
                "query": query,
                "location": location,
                "total_count": 0,
                "datasets": []
            }
        except httpx.HTTPError as e:
            logger.error(f"HTTP error searching data.gov: {e}")
            return {
                "error": f"HTTP error: {str(e)}",
                "query": query,
                "location": location,
                "total_count": 0,
                "datasets": []
            }
        except Exception as e:
            logger.error(f"Error searching data.gov: {e}")
            return {
                "error": str(e),
                "query": query,
                "location": location,
                "total_count": 0,
                "datasets": []
            }

    def _process_search_results(
        self,
        raw_data: Dict[str, Any],
        query: str,
        location: Optional[str]
    ) -> Dict[str, Any]:
        """
        Process raw data.gov search results into structured format.

        Args:
            raw_data: Raw API response
            query: Original search query
            location: Original location filter

        Returns:
            Processed search results
        """
        try:
            result = raw_data.get("result", {})
            total_count = result.get("count", 0)
            results = result.get("results", [])

            datasets = []
            for pkg in results:
                # Extract resource information
                resources = []
                for res in pkg.get("resources", []):
                    resource_info = {
                        "format": res.get("format", "Unknown"),
                        "url": res.get("url", ""),
                        "name": res.get("name", ""),
                        "description": res.get("description", "")
                    }
                    resources.append(resource_info)

                # Check if any resources are APIs
                has_api = any(
                    r.get("format", "").upper() in ["API", "REST", "JSON", "XML"]
                    for r in pkg.get("resources", [])
                )

                # Extract organization info
                org = pkg.get("organization", {})
                organization = {
                    "name": org.get("title", org.get("name", "Unknown")),
                    "description": org.get("description", "")
                } if org else {"name": "Unknown", "description": ""}

                # Build dataset metadata
                dataset = {
                    "title": pkg.get("title", "Untitled"),
                    "name": pkg.get("name", ""),
                    "description": pkg.get("notes", "No description available"),
                    "url": f"https://catalog.data.gov/dataset/{pkg.get('name', '')}",
                    "organization": organization,
                    "resources": resources,
                    "has_api": has_api,
                    "tags": [tag.get("display_name", tag.get("name", ""))
                            for tag in pkg.get("tags", [])],
                    "metadata_created": pkg.get("metadata_created", ""),
                    "metadata_modified": pkg.get("metadata_modified", ""),
                }

                datasets.append(dataset)

            return {
                "success": True,
                "query": query,
                "location": location,
                "total_count": total_count,
                "returned_count": len(datasets),
                "datasets": datasets
            }

        except (KeyError, TypeError) as e:
            logger.error(f"Error processing data.gov results: {e}")
            return {
                "error": f"Error processing results: {str(e)}",
                "query": query,
                "location": location,
                "total_count": 0,
                "datasets": []
            }

    async def get_dataset_details(self, dataset_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific dataset.

        Args:
            dataset_id: Dataset identifier (name or ID)

        Returns:
            Detailed dataset metadata
        """
        try:
            params = {"id": dataset_id}

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/package_show",
                    params=params
                )
                response.raise_for_status()
                data = response.json()

                if not data.get("success"):
                    error_msg = data.get("error", {}).get("message", "Unknown error")
                    raise Exception(f"Data.gov API error: {error_msg}")

                return data.get("result", {})

        except Exception as e:
            logger.error(f"Error fetching dataset details for {dataset_id}: {e}")
            return {"error": str(e), "dataset_id": dataset_id}
