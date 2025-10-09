import asyncio
import logging
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.src.agent.market_agent import create_market_agent, MarketAnalysisAgent

# Import centralized logging
from logging_config import (
    setup_agent_logging, 
    log_server_startup, 
    log_server_ready,
    log_server_shutdown,
    log_request_start,
    log_request_success,
    log_request_error
)

# Configure enhanced logging
logger = setup_agent_logging()

# Global agent instance
agent: Optional[MarketAnalysisAgent] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup the agent on startup/shutdown."""
    global agent

    log_server_startup(logger, "Agent API Server", 8001, "Multi-agent market analysis system")

    try:
        # Initialize the agent
        logger.info("🤖 Initializing Market Analysis Agent...")
        agent = await create_market_agent()
        logger.info("✅ Agent initialized successfully")
        log_server_ready(logger, "Agent API Server", 8001)
        yield
    except Exception as e:
        logger.error(f"❌ Failed to initialize agent: {e}")
        raise
    finally:
        log_server_shutdown(logger, "Agent API Server")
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


class AnalysisResponse(BaseModel):
    """Response model for market analysis."""
    success: bool
    query: str
    locations_analyzed: Optional[list] = None
    data_types: Optional[list] = None
    specialists_used: Optional[list] = None
    report: Optional[str] = None
    error: Optional[str] = None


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
    """Analyze market based on natural language query."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    try:
        log_request_start(logger, "analyze_market", {"query": request.query})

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
            log_request_success(logger, "analyze_market")
            logger.info(f"📊 Analysis completed for query: '{request.query}'")
            if result.get("locations_analyzed"):
                logger.info(f"📍 Locations analyzed: {', '.join(result['locations_analyzed'])}")
            if result.get("data_types"):
                logger.info(f"📈 Data types retrieved: {', '.join(result['data_types'])}")
        else:
            log_request_error(logger, "analyze_market", Exception(result.get('error', 'Unknown error')))

        return response

    except Exception as e:
        log_request_error(logger, "analyze_market", e)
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
