"""
Quick test script for multi-agent workflow.
"""
import asyncio
import logging
from src.agent.market_agent import create_market_agent

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

async def test_multi_agent():
    print("Creating market analysis agent...")
    agent = await create_market_agent()

    print("\n" + agent.get_workflow_diagram())

    # Test with a simple query
    query = "Get me median income for Santa Clara County, California"

    print(f"\n🔍 Testing query: {query}\n")
    print("=" * 60)

    result = await agent.analyze_market(query)

    if result["success"]:
        print("\n✅ Analysis completed successfully!\n")
        print(f"📍 Locations analyzed: {', '.join(result['locations_analyzed'])}")
        print(f"📊 Data types: {', '.join(result['data_types'])}")
        print(f"\n📋 Final Report:\n{'-' * 60}")
        print(result['report'])
        print('-' * 60)

        # Show which specialists were used
        if 'specialist_results' in result.get('raw_data', {}):
            print("\n🤖 Specialists activated:")
            for specialist_name in result['raw_data']['specialist_results'].keys():
                print(f"   - {specialist_name}")
    else:
        print(f"\n❌ Analysis failed: {result['error']}")

if __name__ == "__main__":
    asyncio.run(test_multi_agent())
