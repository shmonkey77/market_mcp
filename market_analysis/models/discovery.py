"""
Type definitions for data.gov search results.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class DataGovResource:
    """Represents a resource (file/API) within a dataset."""
    format: str
    url: str
    name: str
    description: str


@dataclass
class DataGovOrganization:
    """Represents the organization that published a dataset."""
    name: str
    description: str


@dataclass
class DataGovDataset:
    """Represents a dataset from data.gov catalog."""
    title: str
    name: str
    description: str
    url: str
    organization: DataGovOrganization
    resources: List[DataGovResource]
    has_api: bool
    tags: List[str]
    metadata_created: str
    metadata_modified: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "title": self.title,
            "name": self.name,
            "description": self.description,
            "url": self.url,
            "organization": {
                "name": self.organization.name,
                "description": self.organization.description
            },
            "resources": [
                {
                    "format": r.format,
                    "url": r.url,
                    "name": r.name,
                    "description": r.description
                }
                for r in self.resources
            ],
            "has_api": self.has_api,
            "tags": self.tags,
            "metadata_created": self.metadata_created,
            "metadata_modified": self.metadata_modified
        }


@dataclass
class DataGovSearchResults:
    """Represents search results from data.gov."""
    success: bool
    query: str
    location: Optional[str]
    total_count: int
    returned_count: int
    datasets: List[DataGovDataset]
    summary: Optional[str] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        result = {
            "success": self.success,
            "query": self.query,
            "location": self.location,
            "total_count": self.total_count,
            "returned_count": self.returned_count,
            "datasets": [d.to_dict() for d in self.datasets]
        }

        if self.summary:
            result["summary"] = self.summary

        if self.error:
            result["error"] = self.error

        return result
