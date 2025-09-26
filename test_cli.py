#!/usr/bin/env python3
"""
Test CLI for the Market Analysis Agent using mock data.

This script allows you to test the agent functionality without requiring:
- A running MCP server
- Census API access
- Network connectivity

It uses realistic mock demographic data for testing purposes.
"""

import asyncio
import sys
import os
import logging
from dotenv import load_dotenv

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from agent import create_market_agent


async def run_test_queries():
    """Run a series of test queries to demonstrate functionality."""
    
    test_queries = [
        "What are the demographics of Austin, Texas?",
        "Compare the population of San Francisco and Los Angeles",
        "Analyze the income distribution in Travis County, Texas",
        "Show me demographics for Texas state",
        "What are the national demographics of the United States?"
    ]
    
    print("🧪 Running Test Queries with Mock Data")
    print("=" * 50)
    
    try:
        # Create agent with mock data
        agent = await create_market_agent(use_mock_data=True)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Test Query {i}: {query}")
            print("-" * 60)
            
            result = await agent.analyze_market(query)
            
            if result["success"]:
                print("✅ Analysis completed successfully!")
                print(f"📍 Locations: {', '.join(result['locations_analyzed'])}")
                print(f"📈 Data types: {', '.join(result['data_types'])}")
                print(f"\n📄 REPORT PREVIEW (first 500 chars):")
                report_preview = result["report"][:500] + "..." if len(result["report"]) > 500 else result["report"]
                print(report_preview)
            else:
                print("❌ Analysis failed!")
                print(f"Error: {result['error']}")
            
            print("\n" + "=" * 50)
            
            # Small delay between queries
            await asyncio.sleep(1)
        
        print("\n🎉 All test queries completed!")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


async def interactive_test_mode():
    """Run in interactive mode with mock data."""
    
    print("🧪 Interactive Test Mode with Mock Data")
    print("Available mock locations:")
    print("  • Austin, Texas (Travis County)")
    print("  • San Francisco, California")
    print("  • Los Angeles, California") 
    print("  • Texas (state level)")
    print("  • United States (national level)")
    print("=" * 50)
    
    try:
        # Create agent with mock data
        agent = await create_market_agent(use_mock_data=True)
        print("✅ Mock agent initialized successfully!")
        
        while True:
            query = input("\nEnter your test query (or 'quit' to exit): ").strip()
            
            if not query or query.lower() == 'quit':
                break
            
            print(f"\n📊 Analyzing: {query}")
            print("-" * 60)
            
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
        
        print("\n👋 Exiting test mode...")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


async def test_individual_components():
    """Test individual components of the system."""
    
    print("🔧 Testing Individual Components")
    print("=" * 40)
    
    try:
        # Test mock client directly
        print("\n1. Testing Mock MCP Client...")
        from agent.mock_tools import MockMCPMarketAnalysisClient
        
        async with MockMCPMarketAnalysisClient() as client:
            # Test location resolution
            result = await client.resolve_location("Austin, Texas")
            print(f"   Location resolution: {'✅' if result.get('resolved') else '❌'}")
            
            # Test demographic data
            demo_data = await client.get_demographic_profile("Travis County, Texas")
            print(f"   Demographic data: {'✅' if 'population' in demo_data else '❌'}")
            
            # Test locations list
            locations = await client.get_locations_list()
            print(f"   Locations list: {'✅' if 'locations' in locations else '❌'}")
        
        print("\n2. Testing Agent Creation...")
        agent = await create_market_agent(use_mock_data=True)
        print("   Agent creation: ✅")
        
        print("\n3. Testing Workflow Diagram...")
        diagram = agent.get_workflow_diagram()
        print(f"   Workflow diagram: {'✅' if diagram else '❌'}")
        
        print("\n✅ All component tests passed!")
        
    except Exception as e:
        print(f"❌ Component test failed: {e}")
        import traceback
        traceback.print_exc()


def main():
    """Main entry point for test CLI."""
    
    # Load environment variables
    load_dotenv()
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Check for OpenAI API key (still needed for LLM calls)
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not found in environment")
        print("   The agent will fail when trying to make LLM calls")
        print("   Set OPENAI_API_KEY to test the full functionality")
        print()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "auto":
            # Run automated test queries
            print("🚀 Running automated test queries...")
            asyncio.run(run_test_queries())
            
        elif command == "components":
            # Test individual components
            print("🚀 Testing individual components...")
            asyncio.run(test_individual_components())
            
        elif command == "query":
            # Run a specific query
            if len(sys.argv) > 2:
                query = " ".join(sys.argv[2:])
                print(f"🚀 Running specific query: {query}")
                
                async def run_single_query():
                    try:
                        agent = await create_market_agent(use_mock_data=True)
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
                
                asyncio.run(run_single_query())
            else:
                print("❌ Please provide a query after 'query' command")
                print("   Example: python test_cli.py query 'What are the demographics of Austin?'")
        
        elif command == "help":
            print_help()
            
        else:
            print(f"❌ Unknown command: {command}")
            print_help()
    else:
        # Default to interactive mode
        asyncio.run(interactive_test_mode())


def print_help():
    """Print help information."""
    print("""
🧪 Market Analysis Test CLI (Mock Data)

This test CLI uses mock demographic data to test the agent without requiring
a running MCP server or Census API access.

Usage:
  python test_cli.py                    # Interactive test mode
  python test_cli.py auto               # Run automated test queries
  python test_cli.py components         # Test individual components
  python test_cli.py query "question"   # Test a specific query
  python test_cli.py help               # Show this help

Examples:
  python test_cli.py
  python test_cli.py auto
  python test_cli.py query "Compare Austin and San Francisco demographics"
  
Mock Data Available:
  • Travis County, Texas (Austin area)
  • San Francisco County, California
  • Los Angeles County, California
  • Texas (state level)
  • United States (national level)

Environment Variables:
  OPENAI_API_KEY                        # Required for LLM calls (even with mock data)
""")


if __name__ == "__main__":
    main()
