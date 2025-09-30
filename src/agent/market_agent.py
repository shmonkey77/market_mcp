import os
import logging
import asyncio
from typing import Dict, Any
from pprint import pprint
import json
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

try:
    from .state import MarketAnalysisState
    from .multi_agent_nodes import (
        parse_and_route_node,
        execute_specialists_node,
        synthesize_analysis_node,
        generate_final_report_node
    )
    from .tools import MCPMarketAnalysisClient
except ImportError:
    from state import MarketAnalysisState
    from multi_agent_nodes import (
        parse_and_route_node,
        execute_specialists_node,
        synthesize_analysis_node,
        generate_final_report_node
    )
    from tools import MCPMarketAnalysisClient

logger = logging.getLogger(__name__)


def format_analysis_result(result: Dict[str, Any], format_type: str = "summary") -> None:
    """
    Format and display analysis results in different ways.
    
    Args:
        result: The analysis result dictionary
        format_type: "summary", "detailed", "json", or "raw"
    """
    
    if not result.get("success"):
        print(f"❌ Analysis Failed: {result.get('error', 'Unknown error')}")
        return
    
    if format_type == "summary":
        print("\n📊 Market Analysis Summary")
        print("=" * 60)
        print(f"🔍 Query: {result['query']}")
        print(f"📍 Locations: {', '.join(result['locations_analyzed'])}")
        print(f"📈 Data Types: {', '.join(result['data_types'])}")
        print("\n📋 Final Report:")
        print("-" * 40)
        print(result['report'])
        print("-" * 40)
        
    elif format_type == "detailed":
        print("\n📊 Detailed Market Analysis")
        print("=" * 60)
        print(f"🔍 Query: {result['query']}")
        print(f"📍 Locations: {', '.join(result['locations_analyzed'])}")
        print(f"📈 Data Types: {', '.join(result['data_types'])}")
        
        print("\n🔍 Analysis Insights:")
        print("-" * 40)
        print(result['insights']['raw_insights'])
        print("-" * 40)
        
        print("\n📋 Final Report:")
        print("-" * 40)
        print(result['report'])
        print("-" * 40)
        
        print("\n📝 Processing Messages:")
        for i, msg in enumerate(result['messages'], 1):
            print(f"  {i}. {msg}")
            
    elif format_type == "json":
        print("\n📊 Analysis Result (JSON)")
        print("=" * 60)
        clean_result = {k: v for k, v in result.items() if k != 'raw_data'}
        print(json.dumps(clean_result, indent=2, sort_keys=True))
        
    elif format_type == "raw":
        print("\n📊 Analysis Result (Raw)")
        print("=" * 60)
        pprint(result, width=100, depth=3)
        
    else:
        print(f"❌ Unknown format type: {format_type}")
        print("Available formats: summary, detailed, json, raw")


class MarketAnalysisAgent:
    """LangGraph agent for comprehensive market analysis using census demographic data."""

    def __init__(self):
        """Initialize the market analysis agent."""
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build and compile the multi-agent LangGraph workflow."""

        graph = StateGraph(MarketAnalysisState)

        # Add nodes for multi-agent workflow
        graph.add_node("parse_and_route", parse_and_route_node)
        graph.add_node("execute_specialists", execute_specialists_node)
        graph.add_node("synthesize_analysis", synthesize_analysis_node)
        graph.add_node("generate_report", generate_final_report_node)

        # Set entry point
        graph.set_entry_point("parse_and_route")

        # Define workflow edges
        graph.add_edge("parse_and_route", "execute_specialists")
        graph.add_edge("execute_specialists", "synthesize_analysis")
        graph.add_edge("synthesize_analysis", "generate_report")
        graph.add_edge("generate_report", END)

        return graph.compile()

    async def analyze_market(self, query: str) -> Dict[str, Any]:
        """
        Run a complete market analysis based on user query.

        Args:
            query: Natural language query describing the analysis needed

        Returns:
            Dictionary containing the complete analysis results
        """

        logger.info(f"Starting market analysis for query: {query}")

        initial_state: MarketAnalysisState = {
            "messages": [HumanMessage(content=query)],
            "user_query": query,
            "parsed_locations": [],
            "requested_data_types": [],
            "active_specialists": [],
            "specialist_results": {},
            "raw_demographic_data": {},
            "analysis_insights": {},
            "final_report": "",
            "error": None
        }

        try:
            final_state = await self.graph.ainvoke(initial_state)

            if final_state.get("error"):
                logger.error(f"Analysis failed: {final_state['error']}")
                return {
                    "success": False,
                    "error": final_state["error"],
                    "query": query
                }

            logger.info("Market analysis completed successfully")

            return {
                "success": True,
                "query": query,
                "locations_analyzed": [loc["name"] for loc in final_state["parsed_locations"]],
                "data_types": final_state["requested_data_types"],
                "raw_data": final_state["raw_demographic_data"],
                "insights": final_state["analysis_insights"],
                "report": final_state["final_report"],
                "messages": [msg.content for msg in final_state["messages"]]
            }

        except Exception as e:
            logger.error(f"Unexpected error in market analysis: {e}")
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "query": query
            }

    def get_workflow_diagram(self) -> str:
        """Return a text representation of the multi-agent workflow."""
        return """
Multi-Agent Market Analysis Workflow:

                    User Query
                        ↓
            Router Agent (parse_and_route)
        Determines which specialists needed
                        ↓
        ┌───────────────┴───────────────┐
        ↓               ↓               ↓
Demographics    Economic        Geographic
 Specialist     Specialist      Specialist
    (Parallel Execution)
        ↓               ↓               ↓
        └───────────────┬───────────────┘
                        ↓
            Analysis Agent (synthesize)
            Finds patterns & correlations
                        ↓
            Report Generator
        Creates final comprehensive report

Specialists activated dynamically based on query requirements.
Each specialist can work independently and in parallel.
        """


async def create_market_agent() -> MarketAnalysisAgent:
    """
    Factory function to create and initialize the market analysis agent.
    
    Returns:
        Initialized MarketAnalysisAgent instance
    """
    
    load_dotenv()

    required_env_vars = ["OPENAI_API_KEY", "CENSUS_API_KEY"]
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]

    if missing_vars:
        raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    logger.info("Creating market analysis agent...")

    # Initialize and test MCP server connection
    logger.info("Initializing MCP server connection...")
    
    try:
        # Test MCP connection by creating a client and performing a basic operation
        await asyncio.wait_for(_test_mcp_connection(), timeout=30.0)
        logger.info("MCP server connection established successfully")
        
    except asyncio.TimeoutError:
        logger.error("MCP server initialization timed out after 30 seconds")
        logger.info("💡 Suggestion: Ensure your MCP server is running and accessible")
        raise RuntimeError("MCP server connection timeout - please check if the server is accessible")
    except Exception as e:
        logger.error(f"MCP server initialization failed: {e}")
        raise RuntimeError(f"Failed to initialize MCP server connection: {e}")

    agent = MarketAnalysisAgent()
    logger.info("Market analysis agent created successfully")
    return agent


async def _test_mcp_connection() -> None:
    """Test MCP server connection by performing a basic operation."""
    mcp_client = None
    try:
        logger.info("Attempting to connect to MCP server...")
        mcp_client = MCPMarketAnalysisClient()
        await mcp_client.__aenter__()

        logger.info("MCP client connection established, testing functionality...")

        # Test basic connectivity by trying to resolve a simple location
        test_result = await mcp_client.resolve_location("Test Location")

        # If we get here without an exception, the connection works
        logger.info("MCP server connectivity test passed successfully")

    except Exception as e:
        logger.error(f"MCP connectivity test failed: {e}")
        logger.info("This may be due to:")
        logger.info("1. MCP server not running or not accessible")
        logger.info("2. Server taking longer than expected to initialize")
        logger.info("3. Network connectivity issues")
        raise
    finally:
        if mcp_client:
            try:
                await mcp_client.__aexit__(None, None, None)
            except Exception as cleanup_error:
                logger.warning(f"Error during MCP client cleanup: {cleanup_error}")
                # Don't raise cleanup errors


async def main():
    """Main function to run the market analysis agent interactively."""
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    
    print("🚀 Starting Market Analysis Agent...")
    print("Make sure your MCP server is running in another terminal!")
    print()
    
    try:
        # Create the agent
        agent = await create_market_agent()
        print("✅ Market Analysis Agent initialized successfully!")
        print()
        
        # Interactive loop
        while True:
            try:
                query = input("\nEnter your market analysis query (or 'quit' to exit): ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if not query:
                    continue
                
                # Ask for format preference
                print("\nChoose output format:")
                print("1. Summary (default) - Clean report only")
                print("2. Detailed - Insights + report + processing steps")
                print("3. JSON - Full structured data")
                print("4. Raw - Python pprint format")
                
                format_choice = input("Enter choice (1-4) or press Enter for default: ").strip()
                
                format_map = {
                    "1": "summary",
                    "2": "detailed", 
                    "3": "json",
                    "4": "raw",
                    "": "summary"  # default
                }
                
                format_type = format_map.get(format_choice, "summary")
                
                print(f"\n🔍 Analyzing: {query}")
                print("-" * 50)
                
                # Run the analysis
                result = await agent.analyze_market(query)
                
                # Use the new formatter
                format_analysis_result(result, format_type)
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error during analysis: {e}")
                print("Please try again or check your MCP server connection.")
                print()
                
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        print("Make sure your MCP server is running and accessible.")


if __name__ == "__main__":
    asyncio.run(main())
