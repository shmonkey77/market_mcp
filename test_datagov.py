#!/usr/bin/env python3
"""
Test script for data.gov search functionality.
"""

import asyncio
import sys
import os

# Add market_analysis to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'market_analysis'))

from market_analysis.services.discovery_service import DiscoveryService


async def test_search():
    """Test data.gov search functionality."""
    service = DiscoveryService()

    print("=" * 80)
    print("Testing Data.gov Search Tool")
    print("=" * 80)

    # Test 1: Agricultural datasets for Fresno County
    print("\nTest 1: Agricultural datasets for Fresno County")
    print("-" * 80)
    results1 = await service.search_datasets(
        query="agriculture",
        location="Fresno County",
        max_results=5
    )
    print(f"Query: {results1.get('query')}")
    print(f"Location: {results1.get('location')}")
    print(f"Total count: {results1.get('total_count')}")
    print(f"Summary: {results1.get('summary')}")
    print(f"\nDatasets found: {results1.get('returned_count')}")
    for i, dataset in enumerate(results1.get('datasets', [])[:3], 1):
        print(f"\n{i}. {dataset['title']}")
        print(f"   URL: {dataset['url']}")
        print(f"   Org: {dataset['organization']['name']}")
        print(f"   Has API: {dataset['has_api']}")
        print(f"   Description: {dataset['description'][:150]}...")

    # Test 2: Federal contracts
    print("\n" + "=" * 80)
    print("\nTest 2: Federal contracts data")
    print("-" * 80)
    results2 = await service.search_datasets(
        query="federal contracts",
        max_results=5
    )
    print(f"Query: {results2.get('query')}")
    print(f"Total count: {results2.get('total_count')}")
    print(f"Summary: {results2.get('summary')}")
    print(f"\nDatasets found: {results2.get('returned_count')}")
    for i, dataset in enumerate(results2.get('datasets', [])[:3], 1):
        print(f"\n{i}. {dataset['title']}")
        print(f"   URL: {dataset['url']}")
        print(f"   Org: {dataset['organization']['name']}")

    # Test 3: Test routing logic
    print("\n" + "=" * 80)
    print("\nTest 3: Routing logic")
    print("-" * 80)

    test_queries = [
        "what data is available for agriculture",
        "median income for Fresno County",
        "federal contracts in California",
        "unemployment rate",
        "crime statistics"
    ]

    for query in test_queries:
        should_search = service.should_search_datagov(query)
        print(f"Query: '{query}'")
        print(f"  → Should search data.gov: {should_search}")

    # Test 4: Empty results
    print("\n" + "=" * 80)
    print("\nTest 4: Query with no results")
    print("-" * 80)
    results4 = await service.search_datasets(
        query="xyzabc123impossible",
        max_results=5
    )
    print(f"Query: {results4.get('query')}")
    print(f"Total count: {results4.get('total_count')}")
    print(f"Summary: {results4.get('summary')}")

    print("\n" + "=" * 80)
    print("All tests completed!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_search())
