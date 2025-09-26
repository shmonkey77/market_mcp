"""
Market Analysis Agent using LangGraph workflow.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, END
from .state import AgentState
from .nodes import MarketAnalysisNodes
from .tools import MCPTools, MockMCPTools

logger = logging.getLogger(__name__)

class MarketAnalysisAgent:
    """
    LangGraph-based agent for market analysis using demographic data.
    
    Workflow:
    1. Parse user query to extract locations and requirements
    2. Gather demographic data for specified locations
    3. Analyze data to identify patterns and trends
    4. Generate business recommendations report
    """
    
    def __init__(self, use_mock_tools: bool = False, mcp_server_url: str = "http://localhost:8000"):
        """
        Initialize the market analysis agent.
        
        Args:
            use_mock_tools: Whether to use mock tools for testing
            mcp_server_url: URL of the MCP server (if not using mock tools)
        """
        self.use_mock_tools = use_mock_tools
        
        # Initialize tools
        if use_mock_tools:
            self.mcp_tools = MockMCPTools()
        else:
            self.mcp_tools = MCPTools(mcp_server_url)
        
        # Initialize nodes
        self.nodes = MarketAnalysisNodes(self.mcp_tools)
        
        # Build the workflow graph
        self.workflow = self._build_workflow()
        
        logger.info(f"MarketAnalysisAgent initialized with {'mock' if use_mock_tools else 'real'} tools")
    
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow."""
        
        # Create the state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("parse_query", self.nodes.parse_user_query)
        workflow.add_node("gather_data", self.nodes.gather_data)
        workflow.add_node("analyze_data", self.nodes.analyze_data)
        workflow.add_node("generate_report", self.nodes.generate_report)
        
        # Define the workflow edges
        workflow.set_entry_point("parse_query")
        workflow.add_edge("parse_query", "gather_data")
        workflow.add_edge("gather_data", "analyze_data")
        workflow.add_edge("analyze_data", "generate_report")
        workflow.add_edge("generate_report", END)
        
        return workflow.compile()
    
    async def analyze_market(self, user_query: str) -> Dict[str, Any]:
        """
        Run the complete market analysis workflow.
        
        Args:
            user_query: User's market analysis request
            
        Returns:
            Complete analysis results including report and metadata
        """
        logger.info(f"Starting market analysis for query: {user_query}")
        
        try:
            # Initialize state
            initial_state: AgentState = {
                "user_query": user_query,
                "locations": [],
                "analysis_requirements": [],
                "context": "",
                "demographic_data": {},
                "insights": [],
                "key_findings": [],
                "report": "",
                "errors": [],
                "processing_notes": []
            }
            
            # Run the workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            # Prepare results
            results = {
                "success": len(final_state.get("errors", [])) == 0,
                "report": final_state.get("report", ""),
                "locations_analyzed": final_state.get("locations", []),
                "key_findings": final_state.get("key_findings", []),
                "insights": final_state.get("insights", []),
                "context": final_state.get("context", ""),
                "processing_notes": final_state.get("processing_notes", []),
                "errors": final_state.get("errors", [])
            }
            
            if results["success"]:
                logger.info(f"Market analysis completed successfully for {len(results['locations_analyzed'])} locations")
            else:
                logger.warning(f"Market analysis completed with {len(results['errors'])} errors")
            
            return results
            
        except Exception as e:
            error_msg = f"Fatal error in market analysis workflow: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "report": "Analysis failed due to system error. Please try again.",
                "locations_analyzed": [],
                "key_findings": [],
                "insights": [],
                "context": "",
                "processing_notes": [],
                "errors": [error_msg]
            }
    
    async def get_workflow_status(self) -> Dict[str, Any]:
        """Get current workflow status and configuration."""
        return {
            "agent_type": "MarketAnalysisAgent",
            "workflow_nodes": ["parse_query", "gather_data", "analyze_data", "generate_report"],
            "using_mock_tools": self.use_mock_tools,
            "mcp_tools_available": self.mcp_tools is not None
        }
    
    async def close(self):
        """Clean up resources."""
        if self.mcp_tools:
            await self.mcp_tools.close()
        logger.info("MarketAnalysisAgent closed")

# Convenience function for quick analysis
async def quick_market_analysis(query: str, use_mock_tools: bool = True) -> str:
    """
    Quick market analysis function for simple use cases.
    
    Args:
        query: Market analysis query
        use_mock_tools: Whether to use mock data (default True for testing)
        
    Returns:
        Analysis report as string
    """
    agent = MarketAnalysisAgent(use_mock_tools=use_mock_tools)
    
    try:
        results = await agent.analyze_market(query)
        return results.get("report", "No report generated")
    finally:
        await agent.close()

# Example usage
async def main():
    """Example usage of the market analysis agent."""
    
    # Example queries
    test_queries = [
        "Analyze the demographics of Travis County, Texas for a retail business expansion",
        "Compare population and income data between California and Texas for real estate investment",
        "What are the age demographics nationally for a healthcare service targeting seniors?"
    ]
    
    agent = MarketAnalysisAgent(use_mock_tools=True)  # Use mock tools for testing
    
    try:
        for i, query in enumerate(test_queries, 1):
            print(f"\n{'='*60}")
            print(f"TEST {i}: {query}")
            print('='*60)
            
            results = await agent.analyze_market(query)
            
            print(f"Success: {results['success']}")
            print(f"Locations: {results['locations_analyzed']}")
            print(f"Context: {results['context']}")
            
            if results['errors']:
                print(f"Errors: {results['errors']}")
            
            print("\nReport:")
            print(results['report'])
            
    finally:
        await agent.close()

if __name__ == "__main__":
    asyncio.run(main())
