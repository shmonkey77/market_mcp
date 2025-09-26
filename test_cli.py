#!/usr/bin/env python3
"""
Test CLI for Market Analysis Agent with Mock Data.

This script demonstrates the agent functionality using mock data,
perfect for testing without requiring the full MCP server setup.
"""

import asyncio
import sys
import time
from typing import List, Dict, Any

from src.agent import MarketAnalysisAgent, quick_market_analysis

# Test queries with expected behaviors
TEST_QUERIES = [
    {
        "query": "Analyze Travis County, Texas for retail business expansion",
        "description": "County-level analysis for retail context",
        "expected_locations": ["Travis County, Texas"],
        "expected_context": "Retail"
    },
    {
        "query": "Compare demographics between California and Texas for real estate investment opportunities",
        "description": "Multi-state comparison for real estate",
        "expected_locations": ["California", "Texas"],
        "expected_context": "Real Estate"
    },
    {
        "query": "What are the national age demographics for healthcare services targeting seniors?",
        "description": "National analysis for healthcare context",
        "expected_locations": ["United States"],
        "expected_context": "Healthcare"
    },
    {
        "query": "Population and income analysis for restaurant chain expansion in Florida",
        "description": "State-level analysis for restaurant business",
        "expected_locations": ["Florida"],
        "expected_context": "Restaurant"
    },
    {
        "query": "Demographic trends in Cook County, Illinois and Harris County, Texas for tech startup market research",
        "description": "Multi-county comparison for technology context",
        "expected_locations": ["Cook County, Illinois", "Harris County, Texas"],
        "expected_context": "Technology"
    }
]

async def run_single_test(test_case: Dict[str, Any], test_num: int) -> Dict[str, Any]:
    """
    Run a single test case.
    
    Args:
        test_case: Test case configuration
        test_num: Test number for display
        
    Returns:
        Test results
    """
    print(f"\n{'='*80}")
    print(f"TEST {test_num}: {test_case['description']}")
    print('='*80)
    print(f"Query: {test_case['query']}")
    print(f"Expected Locations: {test_case['expected_locations']}")
    print(f"Expected Context: {test_case['expected_context']}")
    print('-'*80)
    
    start_time = time.time()
    
    agent = MarketAnalysisAgent(use_mock_tools=True)  # Always use mock tools
    
    try:
        results = await agent.analyze_market(test_case['query'])
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Analyze results
        success = results['success']
        locations_match = set(results['locations_analyzed']) == set(test_case['expected_locations'])
        context_match = test_case['expected_context'].lower() in results['context'].lower()
        
        print(f"⏱️  Duration: {duration:.2f}s")
        print(f"✅ Success: {success}")
        print(f"📍 Locations Found: {results['locations_analyzed']}")
        print(f"📍 Locations Match Expected: {'✅' if locations_match else '❌'}")
        print(f"🎯 Context: {results['context']}")
        print(f"🎯 Context Match Expected: {'✅' if context_match else '❌'}")
        
        if results['errors']:
            print(f"⚠️  Errors ({len(results['errors'])}):")
            for error in results['errors']:
                print(f"   • {error}")
        
        if results['key_findings']:
            print(f"\n🔍 Key Findings ({len(results['key_findings'])}):")
            for i, finding in enumerate(results['key_findings'], 1):
                print(f"   {i}. {finding}")
        
        print(f"\n📊 REPORT:")
        print('-'*60)
        print(results['report'])
        print('-'*60)
        
        # Return test results
        return {
            "test_num": test_num,
            "success": success,
            "duration": duration,
            "locations_match": locations_match,
            "context_match": context_match,
            "errors": len(results['errors']),
            "findings": len(results['key_findings']),
            "report_length": len(results['report'])
        }
        
    except Exception as e:
        print(f"❌ Test Failed with Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "test_num": test_num,
            "success": False,
            "duration": time.time() - start_time,
            "locations_match": False,
            "context_match": False,
            "errors": 1,
            "findings": 0,
            "report_length": 0,
            "exception": str(e)
        }
    
    finally:
        await agent.close()

async def run_all_tests() -> List[Dict[str, Any]]:
    """Run all test cases."""
    print("🧪 MARKET ANALYSIS AGENT - TEST SUITE")
    print("="*80)
    print(f"Running {len(TEST_QUERIES)} test cases with mock data...")
    print("="*80)
    
    results = []
    
    for i, test_case in enumerate(TEST_QUERIES, 1):
        result = await run_single_test(test_case, i)
        results.append(result)
        
        # Brief pause between tests
        if i < len(TEST_QUERIES):
            print("\n⏸️  Pausing briefly between tests...")
            await asyncio.sleep(1)
    
    return results

def print_test_summary(results: List[Dict[str, Any]]):
    """Print summary of all test results."""
    print(f"\n{'='*80}")
    print("TEST SUMMARY")
    print('='*80)
    
    total_tests = len(results)
    successful_tests = sum(1 for r in results if r['success'])
    location_matches = sum(1 for r in results if r['locations_match'])
    context_matches = sum(1 for r in results if r['context_match'])
    total_duration = sum(r['duration'] for r in results)
    avg_duration = total_duration / total_tests if total_tests > 0 else 0
    
    print(f"📊 Overall Results:")
    print(f"   • Total Tests: {total_tests}")
    print(f"   • Successful: {successful_tests}/{total_tests} ({successful_tests/total_tests*100:.1f}%)")
    print(f"   • Location Parsing: {location_matches}/{total_tests} ({location_matches/total_tests*100:.1f}%)")
    print(f"   • Context Detection: {context_matches}/{total_tests} ({context_matches/total_tests*100:.1f}%)")
    print(f"   • Total Duration: {total_duration:.2f}s")
    print(f"   • Average Duration: {avg_duration:.2f}s per test")
    
    print(f"\n📋 Individual Test Results:")
    for result in results:
        status = "✅" if result['success'] else "❌"
        locations = "✅" if result['locations_match'] else "❌"
        context = "✅" if result['context_match'] else "❌"
        
        print(f"   Test {result['test_num']}: {status} Success | {locations} Locations | {context} Context | {result['duration']:.2f}s")
        
        if 'exception' in result:
            print(f"      Exception: {result['exception']}")
    
    print(f"\n🎯 Performance Metrics:")
    print(f"   • Average Findings per Test: {sum(r['findings'] for r in results) / total_tests:.1f}")
    print(f"   • Average Report Length: {sum(r['report_length'] for r in results) / total_tests:.0f} chars")
    print(f"   • Total Errors: {sum(r['errors'] for r in results)}")
    
    # Overall assessment
    if successful_tests == total_tests and location_matches >= total_tests * 0.8 and context_matches >= total_tests * 0.8:
        print(f"\n🎉 ASSESSMENT: EXCELLENT - All tests passed with good parsing accuracy!")
    elif successful_tests >= total_tests * 0.8:
        print(f"\n✅ ASSESSMENT: GOOD - Most tests passed successfully!")
    elif successful_tests >= total_tests * 0.6:
        print(f"\n⚠️  ASSESSMENT: NEEDS IMPROVEMENT - Some tests failed!")
    else:
        print(f"\n❌ ASSESSMENT: POOR - Many tests failed, needs debugging!")

async def run_quick_demo():
    """Run a quick demo of the quick_market_analysis function."""
    print("\n" + "="*80)
    print("QUICK ANALYSIS DEMO")
    print("="*80)
    
    demo_query = "Quick demographics overview for Austin, Texas retail market"
    print(f"Demo Query: {demo_query}")
    print("-"*80)
    
    start_time = time.time()
    report = await quick_market_analysis(demo_query, use_mock_tools=True)
    duration = time.time() - start_time
    
    print(report)
    print("-"*80)
    print(f"⏱️  Duration: {duration:.2f}s")

async def interactive_test_mode():
    """Run interactive test mode."""
    print("\n" + "="*80)
    print("INTERACTIVE TEST MODE")
    print("="*80)
    print("Enter test queries to see how the agent parses and responds.")
    print("Type 'quit' to exit, 'demo' to run predefined tests.")
    print("="*80)
    
    agent = MarketAnalysisAgent(use_mock_tools=True)
    
    try:
        while True:
            query = input("\n📝 Test Query: ").strip()
            
            if not query:
                continue
            
            if query.lower() in ['quit', 'exit', 'q']:
                break
            
            if query.lower() == 'demo':
                await agent.close()
                results = await run_all_tests()
                print_test_summary(results)
                agent = MarketAnalysisAgent(use_mock_tools=True)
                continue
            
            print(f"\n🔄 Testing: {query}")
            print("-"*50)
            
            start_time = time.time()
            results = await agent.analyze_market(query)
            duration = time.time() - start_time
            
            print(f"⏱️  Duration: {duration:.2f}s")
            print(f"✅ Success: {results['success']}")
            print(f"📍 Locations: {results['locations_analyzed']}")
            print(f"🎯 Context: {results['context']}")
            
            if results['errors']:
                print(f"⚠️  Errors: {results['errors']}")
            
            print(f"\n📊 Report Preview:")
            preview = results['report'][:200] + "..." if len(results['report']) > 200 else results['report']
            print(preview)
    
    finally:
        await agent.close()

def main():
    """Main entry point for test CLI."""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--interactive":
            asyncio.run(interactive_test_mode())
        elif sys.argv[1] == "--quick":
            asyncio.run(run_quick_demo())
        elif sys.argv[1] == "--help":
            print("Test CLI for Market Analysis Agent")
            print("\nUsage:")
            print("  python test_cli.py           # Run all predefined tests")
            print("  python test_cli.py --interactive  # Interactive test mode")
            print("  python test_cli.py --quick        # Quick demo")
            print("  python test_cli.py --help         # Show this help")
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print("Use --help for usage information")
    else:
        # Run all tests by default
        async def main_tests():
            results = await run_all_tests()
            print_test_summary(results)
            
            # Also run quick demo
            await run_quick_demo()
        
        asyncio.run(main_tests())

if __name__ == "__main__":
    main()
