#!/usr/bin/env python3
"""
CLI interface for the Market Analysis Agent.
"""

import asyncio
import sys
from dotenv import load_dotenv
from src.agent import create_market_agent


async def main():
    """Run the market analysis agent with user input."""
    
    load_dotenv()
    
    if len(sys.argv) > 1:
        # Use command line argument
        query = " ".join(sys.argv[1:])
    else:
        # Interactive mode
        print("🔍 Market Analysis Agent CLI")
        print("=" * 40)
        query = input("Enter your market analysis query: ").strip()
        
        if not query:
            print("❌ No query provided!")
            return

    print(f"\n📊 Analyzing: {query}")
    print("-" * 60)

    try:
        agent = await create_market_agent()
        result = await agent.analyze_market(query)

        if result["success"]:
            print("✅ Analysis completed successfully!")
            print(f"📍 Locations: {', '.join(result['locations_analyzed'])}")
            print(f"📈 Data types: {', '.join(result['data_types'])}")
            print("\n📄 REPORT:")
            print(result["report"])
        else:
            print("❌ Analysis failed!")
            print(f"Error: {result['error']}")

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    print("Starting market analysis agent...")
    asyncio.run(main())
