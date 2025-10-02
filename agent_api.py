"""
FastAPI server for the Market Analysis AI Agent.
Provides REST API endpoints to interact with the multi-agent system.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.agent.market_agent import create_market_agent, MarketAnalysisAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global agent instance
agent: Optional[MarketAnalysisAgent] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup the agent on startup/shutdown."""
    global agent

    logger.info("Starting Market Analysis AI Agent server...")

    try:
        # Initialize the agent
        agent = await create_market_agent()
        logger.info("✅ Agent initialized successfully")
        yield
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        raise
    finally:
        logger.info("Shutting down Market Analysis AI Agent server...")
        agent = None


# Create FastAPI app
app = FastAPI(
    title="Market Analysis AI Agent API",
    description="Multi-agent system for comprehensive market analysis using census data",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class AnalysisRequest(BaseModel):
    """Request model for market analysis."""
    query: str = Field(..., description="Natural language query for market analysis", min_length=1)

    class Config:
        json_schema_extra = {
            "example": {
                "query": "Get me median income for Santa Clara County, California"
            }
        }


class AnalysisResponse(BaseModel):
    """Response model for market analysis."""
    success: bool
    query: str
    locations_analyzed: Optional[list] = None
    data_types: Optional[list] = None
    specialists_used: Optional[list] = None
    report: Optional[str] = None
    error: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "query": "Get me median income for Santa Clara County, California",
                "locations_analyzed": ["Santa Clara County, California"],
                "data_types": ["income"],
                "specialists_used": ["Economic Specialist", "Geographic Specialist"],
                "report": "# Market Analysis Report...",
                "error": None
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    agent_initialized: bool


# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Market Analysis AI Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy" if agent is not None else "unhealthy",
        agent_initialized=agent is not None
    )


@app.get("/workflow")
async def get_workflow():
    """Get the workflow diagram of the multi-agent system."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    return {
        "diagram": agent.get_workflow_diagram(),
        "description": "Multi-agent workflow with parallel specialist execution"
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_market(request: AnalysisRequest):
    """
    Analyze market based on natural language query.

    The multi-agent system will:
    1. Parse the query and route to appropriate specialists
    2. Execute specialists in parallel (Demographics, Economic, Geographic)
    3. Synthesize insights from all specialists
    4. Generate a comprehensive market analysis report
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    try:
        logger.info(f"Received analysis request: {request.query}")

        # Run analysis
        result = await agent.analyze_market(request.query)

        # Add specialists info if available
        specialists_used = None
        if result.get("success") and "insights" in result:
            insights = result.get("insights", {})
            specialists_used = insights.get("specialists_used", [])

        response = AnalysisResponse(
            success=result["success"],
            query=result["query"],
            locations_analyzed=result.get("locations_analyzed"),
            data_types=result.get("data_types"),
            specialists_used=specialists_used,
            report=result.get("report"),
            error=result.get("error")
        )

        if result["success"]:
            logger.info(f"Analysis completed successfully for: {request.query}")
        else:
            logger.error(f"Analysis failed: {result.get('error')}")

        return response

    except Exception as e:
        logger.error(f"Error processing analysis request: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/specialists")
async def list_specialists():
    """List available specialist agents and their capabilities."""
    from src.agent.specialists import SPECIALISTS

    specialists_info = {}
    for name, specialist_class in SPECIALISTS.items():
        specialist = specialist_class()
        specialists_info[name] = {
            "name": specialist.name,
            "description": specialist.description
        }

    return {
        "specialists": specialists_info,
        "total": len(specialists_info)
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "agent_api:app",
        host="0.0.0.0",
        port=8001,
        reload=False,
        log_level="info"
    )
