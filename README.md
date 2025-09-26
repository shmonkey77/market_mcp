# Market Analysis MCP Server

A comprehensive MCP (Model Context Protocol) server for demographic and market analysis using Census ACS data, now running over **streamable HTTPS** instead of stdio.

## Architecture

This system uses **HTTPS with SSE (Server-Sent Events)** for MCP communication instead of the traditional stdio approach:

- **MCP Server**: Runs on `https://localhost:8000` using FastAPI and uvicorn
- **MCP Client**: Connects via HTTPS using SSE transport
- **Self-signed certificates**: Auto-generated for development use
- **Port 8000**: Configurable HTTPS port for server-agent communication

## Project Structure

```
market-analysis/
├── src/
│   └── agent/
│       ├── __init__.py
│       ├── market_agent.py      # Main agent implementation
│       ├── nodes.py             # LangGraph workflow nodes
│       ├── state.py             # Agent state management
│       ├── tools.py             # MCP client tools
│       ├── prompts.py           # LLM prompts
│       └── mock_tools.py        # Mock data for testing
├── market_analysis/             # MCP Server (original working server)
│   ├── clients/
│   ├── services/
│   ├── models/
│   ├── utils/
│   ├── config.py
│   └── main.py                  # MCP server entry point
├── cli.py                       # Command-line interface
├── test_cli.py                  # Test CLI with mock data
├── start_both.py                # Start server + agent together
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Features

### MCP Server
- **County Demographics**: Detailed demographic data for US counties
- **State Demographics**: State-level demographic analysis
- **National Demographics**: US-wide demographic statistics
- **Location Resolution**: Smart location name resolution
- **Multiple Data Sources**: ACS 1-year and 5-year estimates

### AI Agent
- **Natural Language Queries**: Ask questions in plain English
- **Multi-location Analysis**: Compare multiple locations
- **Comprehensive Reports**: Professional market analysis reports
- **Workflow Visualization**: Clear analysis workflow
- **Error Handling**: Robust error handling and recovery

## Installation

1. **Clone and navigate to the project**:
   ```bash
   cd /path/to/market_mcp
   ```

2. **Install dependencies with uv**:
   ```bash
   uv sync
   ```

3. **Set up environment variables**:
   ```bash
   # Required for AI agent
   export OPENAI_API_KEY="your-openai-api-key"

   # Optional for MCP server (improves rate limits)
   export CENSUS_API_KEY="your-census-api-key"
   ```

## Usage

### Quick Start (Both Server + Agent)
```bash
python start_both.py
```

### Start Components Separately

**Start only the HTTPS MCP server**:
```bash
python start_both.py server
# Server will run at https://localhost:8000
```

**Start only the agent** (connects to HTTPS server):
```bash
python start_both.py agent
```

**Run agent with a specific query**:
```bash
python start_both.py agent "Analyze demographics for Austin, Texas"
```

### Using the CLI directly
```bash
python cli.py "What are the demographics of San Francisco?"
```

### Testing with Mock Data
For development and testing without requiring MCP server setup:

```bash
# Interactive test mode
python test_cli.py

# Run automated test queries
python test_cli.py auto

# Test individual components
python test_cli.py components

# Test a specific query
python test_cli.py query "Compare Austin and San Francisco demographics"
```

## Example Queries

- "What are the demographics of Austin, Texas?"
- "Compare the population of San Francisco and Los Angeles"
- "Analyze the income distribution in Travis County"
- "What's the racial composition of New York state?"
- "Show me age demographics for Miami-Dade County"

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | OpenAI API key for the AI agent |
| `CENSUS_API_KEY` | No | US Census API key (improves rate limits) |
| `LOG_LEVEL` | No | Logging level (default: INFO) |

## Testing

The project includes comprehensive testing capabilities using mock data:

### Mock Data Testing
- **No MCP server required**: Test the agent without running the full server
- **No Census API needed**: Uses realistic mock demographic data
- **Fast iteration**: Quick testing during development
- **Comprehensive coverage**: Tests all major functionality

### Available Test Modes
1. **Interactive Testing**: `python test_cli.py`
2. **Automated Test Suite**: `python test_cli.py auto`
3. **Component Testing**: `python test_cli.py components`
4. **Single Query Testing**: `python test_cli.py query "your question"`

### Mock Data Locations
- Travis County, Texas (Austin area)
- San Francisco County, California
- Los Angeles County, California
- Texas (state level)
- United States (national level)

## Development

### Project Structure Details

- **`src/agent/`**: Contains the LangGraph-based AI agent
  - Uses OpenAI GPT-4 for natural language processing
  - Implements a workflow: Parse → Gather → Analyze → Report
  - Connects to MCP server for data retrieval
  - Includes mock tools for testing without server

- **`market_analysis/`**: Contains the complete MCP server implementation
  - Provides demographic data from US Census ACS
  - Supports county, state, and national level data
  - Handles location resolution and data formatting
  - Complete with clients, services, models, and utilities

### Adding New Features

1. **New MCP Tools**: Add to `market_analysis/main.py`
2. **Agent Workflow**: Modify `src/agent/nodes.py`
3. **Data Processing**: Extend services in `market_analysis/services/`

## API Reference

### MCP Server Tools

- `get_county_demographics(location)`: County-level demographics
- `get_state_demographics(state)`: State-level demographics  
- `get_national_demographics()`: National demographics
- `get_demographic_profile(location, geography_type)`: Unified demographics
- `get_locations_list(geography_type, state)`: Available locations
- `resolve_location(location)`: Location resolution

### Agent Methods

- `analyze_market(query)`: Main analysis method
- `get_workflow_diagram()`: Workflow visualization

## License

This project is licensed under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Network Configuration

- **Server URL**: `https://localhost:8000`
- **MCP Endpoint**: `https://localhost:8000/mcp/sse`
- **Protocol**: HTTPS with self-signed certificates
- **Port**: 8000 (configurable in `market_analysis/main.py`)

## Key Changes from stdio

1. **Server Communication**: Uses FastAPI with SSE transport instead of stdin/stdout
2. **Client Connection**: Uses HTTP client with SSL context instead of stdio streams
3. **Security**: HTTPS with self-signed certificates (dev-friendly)
4. **Scalability**: Multiple clients can connect to the same server instance

## Dependencies

- **Core MCP**: `mcp>=0.5.0`
- **HTTP**: `httpx>=0.24.0`, `fastapi>=0.100.0`, `uvicorn[standard]>=0.23.0`
- **SSL**: `cryptography>=41.0.0`
- **Agent**: `langchain-core`, `langchain-openai`, `langgraph`, `openai`

## Troubleshooting

### Common Issues

1. **HTTPS MCP Server Connection Failed**
   - Ensure the server is running on port 8000
   - Check that certificates are generated (`server.crt`, `server.key`)
   - Verify no other process is using port 8000

2. **SSL Certificate Issues**
   - Delete `server.crt` and `server.key` to regenerate certificates
   - Ensure cryptography package is installed

3. **Agent Connection Timeout**
   - The client waits 30 seconds for server connection
   - Ensure HTTPS server is fully started before connecting

4. **Port Conflicts**
   - If port 8000 is in use, modify the port in `market_analysis/main.py` line 450

### Debug Mode

Set environment variable for detailed logging:
```bash
export LOG_LEVEL=DEBUG
python start_both.py
```

### SSL Certificates
The system automatically generates self-signed certificates (`server.crt` and `server.key`) on first run.
