#!/usr/bin/env python3
"""
Command Line Interface for Market Analysis Agent.
"""

import asyncio
import argparse
import sys
import logging
from typing import Optional

from src.agent import MarketAnalysisAgent, quick_market_analysis

def setup_logging(verbose: bool = False):
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

async def run_analysis(query: str, use_mock: bool = False, verbose: bool = False) -> None:
    """
    Run market analysis with the given query.
    
    Args:
        query: Market analysis query
        use_mock: Whether to use mock data
        verbose: Enable verbose output
    """
    setup_logging(verbose)
    
    print(f"\n{'='*60}")
    print("MARKET ANALYSIS AGENT")
    print('='*60)
    print(f"Query: {query}")
    print(f"Data Source: {'Mock Data' if use_mock else 'Live MCP Server'}")
    print('='*60)
    
    agent = MarketAnalysisAgent(use_mock_tools=use_mock)
    
    try:
        results = await agent.analyze_market(query)
        
        # Display results
        print(f"\nStatus: {'✅ Success' if results['success'] else '❌ Failed'}")
        
        if results['locations_analyzed']:
            print(f"Locations Analyzed: {', '.join(results['locations_analyzed'])}")
        
        if results['context']:
            print(f"Business Context: {results['context']}")
        
        if results['errors']:
            print(f"\n⚠️  Errors:")
            for error in results['errors']:
                print(f"  • {error}")
        
        if verbose and results['processing_notes']:
            print(f"\n📝 Processing Notes:")
            for note in results['processing_notes']:
                print(f"  • {note}")
        
        if results['key_findings']:
            print(f"\n🔍 Key Findings:")
            for i, finding in enumerate(results['key_findings'], 1):
                print(f"  {i}. {finding}")
        
        print(f"\n📊 ANALYSIS REPORT")
        print('-' * 60)
        print(results['report'])
        print('-' * 60)
        
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)
    finally:
        await agent.close()

async def run_interactive_mode(use_mock: bool = False, verbose: bool = False):
    """Run interactive mode for continuous queries."""
    setup_logging(verbose)
    
    print("\n" + "="*60)
    print("MARKET ANALYSIS AGENT - INTERACTIVE MODE")
    print("="*60)
    print("Enter your market analysis queries. Type 'quit' or 'exit' to stop.")
    print(f"Using: {'Mock Data' if use_mock else 'Live MCP Server'}")
    print("="*60)
    
    agent = MarketAnalysisAgent(use_mock_tools=use_mock)
    
    try:
        while True:
            try:
                query = input("\n📝 Enter your query: ").strip()
                
                if not query:
                    continue
                    
                if query.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye! 👋")
                    break
                
                print(f"\n🔄 Analyzing: {query}")
                print("-" * 40)
                
                results = await agent.analyze_market(query)
                
                if results['success']:
                    print("✅ Analysis Complete")
                    if results['locations_analyzed']:
                        print(f"📍 Locations: {', '.join(results['locations_analyzed'])}")
                    
                    print(f"\n📊 REPORT:")
                    print(results['report'])
                else:
                    print("❌ Analysis Failed")
                    for error in results['errors']:
                        print(f"  • {error}")
                
            except KeyboardInterrupt:
                print("\n\nExiting interactive mode...")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                if verbose:
                    import traceback
                    traceback.print_exc()
                
    finally:
        await agent.close()

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Market Analysis Agent CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "Analyze Travis County, Texas for retail expansion"
  %(prog)s --interactive --mock
  %(prog)s --query "Compare California and Texas demographics" --verbose
  %(prog)s --quick "National age distribution analysis"
        """
    )
    
    # Query options
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "query", 
        nargs="?", 
        help="Market analysis query (if not using other options)"
    )
    group.add_argument(
        "--query", "-q",
        help="Market analysis query"
    )
    group.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    group.add_argument(
        "--quick",
        help="Quick analysis (simplified output)"
    )
    
    # Configuration options
    parser.add_argument(
        "--mock", "-m",
        action="store_true",
        help="Use mock data instead of live MCP server"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    # Determine the query
    query = args.query or args.query or args.quick
    
    try:
        if args.interactive:
            asyncio.run(run_interactive_mode(args.mock, args.verbose))
        elif args.quick:
            async def quick_run():
                setup_logging(args.verbose)
                report = await quick_market_analysis(args.quick, use_mock_tools=args.mock)
                print("\n📊 QUICK ANALYSIS REPORT")
                print("=" * 40)
                print(report)
                print("=" * 40)
            
            asyncio.run(quick_run())
        elif query:
            asyncio.run(run_analysis(query, args.mock, args.verbose))
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)

if __name__ == "__main__":
    main()
