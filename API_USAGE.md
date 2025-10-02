# Market Analysis AI Agent API

FastAPI-based REST API for the multi-agent market analysis system.

## Quick Start

### 1. Start the System

Start both the MCP server and Agent API:

```bash
python run_agent_server.py
```

This will:
- Start MCP Server on port 8000
- Start Agent API on port 8001
- Wait for both to initialize
- Keep them running until you press Ctrl+C

### 2. Use the Client

#### Simple Query
```bash
python agent_client.py "Get median income for Santa Clara County, California"
```

#### Interactive Mode
```bash
python agent_client.py --interactive
```

Then type your queries or commands:
- `workflow` - Show the workflow diagram
- `specialists` - List available specialists
- Your query - Analyze market data
- `quit` - Exit

#### Other Commands
```bash
# Show workflow diagram
python agent_client.py --workflow

# List specialists
python agent_client.py --specialists

# Show help
python agent_client.py --help
```

## API Endpoints

Once the server is running, you can access:

### Interactive Documentation
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

### Endpoints

#### `GET /`
Root endpoint with API information.

**Response:**
```json
{
  "name": "Market Analysis AI Agent API",
  "version": "1.0.0",
  "docs": "/docs",
  "health": "/health"
}
```

#### `GET /health`
Check if the API and agent are healthy.

**Response:**
```json
{
  "status": "healthy",
  "agent_initialized": true
}
```

#### `GET /workflow`
Get the multi-agent workflow diagram.

**Response:**
```json
{
  "diagram": "...",
  "description": "Multi-agent workflow with parallel specialist execution"
}
```

#### `GET /specialists`
List all available specialist agents.

**Response:**
```json
{
  "specialists": {
    "demographics": {
      "name": "Demographics Specialist",
      "description": "Expert in population demographics..."
    },
    "economic": {
      "name": "Economic Specialist",
      "description": "Expert in economic indicators..."
    },
    "geographic": {
      "name": "Geographic Specialist",
      "description": "Expert in location analysis..."
    }
  },
  "total": 3
}
```

#### `POST /analyze`
Analyze market data based on a natural language query.

**Request:**
```json
{
  "query": "Get median income for Santa Clara County, California"
}
```

**Response:**
```json
{
  "success": true,
  "query": "Get median income for Santa Clara County, California",
  "locations_analyzed": ["Santa Clara County, California"],
  "data_types": ["income"],
  "specialists_used": ["Economic Specialist", "Geographic Specialist"],
  "report": "# Market Analysis Report...",
  "error": null
}
```

## Using with cURL

```bash
# Health check
curl http://localhost:8001/health

# Get workflow
curl http://localhost:8001/workflow

# List specialists
curl http://localhost:8001/specialists

# Analyze market
curl -X POST http://localhost:8001/analyze \
  -H "Content-Type: application/json" \
  -d '{"query": "Get median income for Santa Clara County, California"}'
```

## Using with Python

```python
import requests

# Analyze market
response = requests.post(
    "http://localhost:8001/analyze",
    json={"query": "Get median income for Santa Clara County, California"}
)

result = response.json()

if result["success"]:
    print(result["report"])
else:
    print(f"Error: {result['error']}")
```

## Architecture

```
┌─────────────────────┐
│   Client Script     │
│ (agent_client.py)   │
└──────────┬──────────┘
           │ HTTP (port 8001)
           ↓
┌─────────────────────┐
│   FastAPI Server    │
│   (agent_api.py)    │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│  Multi-Agent System │
│ (market_agent.py)   │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│    MCP Server       │
│   (port 8000)       │
└─────────────────────┘
           │
           ↓
      Census API
```

## Port Configuration

- **MCP Server**: 8000
- **Agent API**: 8001

Both are configurable in their respective files if needed.

## Error Handling

The API provides detailed error messages:

```json
{
  "success": false,
  "query": "...",
  "error": "Detailed error message",
  "locations_analyzed": null,
  "data_types": null,
  "specialists_used": null,
  "report": null
}
```

## Performance Notes

- Typical query takes 10-30 seconds
- Specialists run in parallel for better performance
- First query may take longer due to initialization
- API has 120s timeout for long-running queries

## Development

### Running Individual Components

```bash
# Just MCP server
uv run python market_analysis/main.py

# Just Agent API (requires MCP server running)
uv run python agent_api.py
```

### Testing

```bash
# Test the multi-agent system directly
uv run python test_multi_agent.py

# Test via API
python agent_client.py "test query"
```

## Troubleshooting

### Port Already in Use
If port 8000 or 8001 is in use:
```bash
# Find and kill the process
lsof -i :8000
lsof -i :8001
kill -9 <PID>
```

### Agent Not Initializing
Check that:
1. MCP server is running on port 8000
2. Environment variables are set (OPENAI_API_KEY, CENSUS_API_KEY)
3. Check logs in the terminal running `run_agent_server.py`

### Slow Responses
- First query is always slower (initialization)
- Check your internet connection (Census API calls)
- Check OpenAI API rate limits
