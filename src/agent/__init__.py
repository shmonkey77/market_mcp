"""
Market Analysis Agent Package

This package contains the LangGraph-based market analysis agent that uses
demographic data from the MCP server to generate comprehensive market reports.
"""

from .market_agent import MarketAnalysisAgent, create_market_agent

__all__ = ["MarketAnalysisAgent", "create_market_agent"]
