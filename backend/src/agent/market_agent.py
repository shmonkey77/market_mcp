import os
import logging
import asyncio
from typing import Dict, Any
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

# Import centralized logging
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from logging_config import setup_agent_logging, log_analysis_step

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

logger = setup_agent_logging()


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

        log_analysis_step(logger, "Starting market analysis", f"Query: '{query}'")

        initial_state: MarketAnalysisState = {
            "messages": [HumanMessage(content=query)],
            "user_query": query,
            "parsed_locations": [],
            "requested_data_types": [],
            "primary_focus": None,
            "specific_questions": [],
            "analysis_scope": None,
            "analysis_type": None,
            "active_specialists": [],
            "specialist_results": {},
            "raw_demographic_data": {},
            "analysis_insights": {},
            "final_report": "",
            "error": None
        }

        try:
            log_analysis_step(logger, "Executing multi-agent workflow")
            final_state = await self.graph.ainvoke(initial_state)

            if final_state.get("error"):
                logger.error(f"❌ Analysis failed: {final_state['error']}")
                return {
                    "success": False,
                    "error": final_state["error"],
                    "query": query
                }

            log_analysis_step(logger, "Market analysis completed successfully")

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
            logger.error(f"❌ Unexpected error in market analysis: {e}")
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "query": query
            }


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

    logger.info("🤖 Creating market analysis agent...")

    # Initialize and test MCP server connection
    logger.info("📡 Initializing MCP server connection...")
    
    try:
        # Test MCP connection by creating a client and performing a basic operation
        await asyncio.wait_for(_test_mcp_connection(), timeout=30.0)
        logger.info("✅ MCP server connection established successfully")
        
    except asyncio.TimeoutError:
        logger.error("❌ MCP server initialization timed out after 30 seconds")
        logger.info("💡 Suggestion: Ensure your MCP server is running and accessible")
        raise RuntimeError("MCP server connection timeout - please check if the server is accessible")
    except Exception as e:
        logger.error(f"❌ MCP server initialization failed: {e}")
        raise RuntimeError(f"Failed to initialize MCP server connection: {e}")

    agent = MarketAnalysisAgent()
    logger.info("✅ Market analysis agent created successfully")
    return agent


async def _test_mcp_connection() -> None:
    """Test MCP server connection by performing a basic operation."""
    mcp_client = None
    try:
        logger.info("🔌 Attempting to connect to MCP server...")
        mcp_client = MCPMarketAnalysisClient()
        await mcp_client.__aenter__()

        logger.info("🧪 Testing MCP server functionality...")

        # Test basic connectivity by trying to resolve a simple location
        test_result = await mcp_client.resolve_location("Test Location")

        # If we get here without an exception, the connection works
        logger.info("✅ MCP server connectivity test passed successfully")

    except Exception as e:
        logger.error(f"❌ MCP connectivity test failed: {e}")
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
                logger.warning(f"⚠️  Error during MCP client cleanup: {cleanup_error}")
                # Don't raise cleanup errors
