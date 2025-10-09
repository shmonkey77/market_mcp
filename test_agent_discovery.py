#!/usr/bin/env python3
"""
Test script to verify the agent can use data.gov discovery tools.
"""

import asyncio
import sys
from src.agent.tools import MCPMarketAnalysisClient


async def test_datagov_integration():
    """Test data.gov integration with the MCP client."""
    print("=" * 80)
    print("Testing Data.gov Integration with MCP Client")
    print("=" * 80)

    async with MCPMarketAnalysisClient() as client:
        # Test 1: List available tools
        print("\n1. Checking available tools...")
        print("-" * 80)
        tools = await client.list_available_tools()
        tool_names = [tool.name if hasattr(tool, 'name') else str(tool) for tool in tools]

        print(f"Total tools available: {len(tools)}")
        print("\nData.gov tools:")
        datagov_tools = [name for name in tool_names if 'datagov' in str(name).lower() or 'dataset' in str(name).lower()]
        for tool in datagov_tools:
            print(f"  ✓ {tool}")

        if not datagov_tools:
            print("  ❌ No data.gov tools found!")
            print("\nAll available tools:")
            for tool in tool_names:
                print(f"  - {tool}")

        # Test 2: Search data.gov
        print("\n\n2. Testing data.gov search...")
        print("-" * 80)

        query = "agriculture"
        location = "Fresno County"

        print(f"Query: {query}")
        print(f"Location: {location}")
        print()

        try:
            results = await client.search_datagov(
                query=query,
                location=location,
                max_results=5
            )

            print(f"✓ Search completed successfully")
            print(f"  Total datasets found: {results.get('total_count', 0)}")
            print(f"  Returned: {results.get('returned_count', 0)}")
            print(f"  Summary: {results.get('summary', 'N/A')}")

            if results.get('datasets'):
                print(f"\n  Top 3 datasets:")
                for i, dataset in enumerate(results['datasets'][:3], 1):
                    print(f"    {i}. {dataset.get('title', 'Untitled')}")
                    print(f"       Org: {dataset.get('organization', {}).get('name', 'Unknown')}")
                    print(f"       Has API: {dataset.get('has_api', False)}")
                    print(f"       URL: {dataset.get('url', 'N/A')}")
                    print()
        except Exception as e:
            print(f"❌ Error during search: {e}")
            import traceback
            traceback.print_exc()

        # Test 3: Test with specialist routing logic
        print("\n\n3. Testing specialist can_handle logic...")
        print("-" * 80)

        from src.agent.specialists import DiscoverySpecialist

        discovery = DiscoverySpecialist()

        test_queries = [
            ("what agricultural datasets exist for Fresno County", True),
            ("median income for Fresno County", False),
            ("find federal contract data", True),
            ("unemployment rate in California", False),
            ("what data is available about crime in San Francisco", True),
        ]

        for query, expected in test_queries:
            result = await discovery.can_handle(query, [])
            status = "✓" if result == expected else "❌"
            print(f"  {status} '{query}'")
            print(f"      Expected: {expected}, Got: {result}")
            print()

    print("=" * 80)
    print("Test completed!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_datagov_integration())
