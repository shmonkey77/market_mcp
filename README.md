# Market Analysis Agent

A comprehensive market analysis system combining an MCP (Model Context Protocol) server for demographic data with a LangGraph-based agent for intelligent analysis and business recommendations.

## Project Structure

```
market_mcp/
├── src/
│   └── agent/
│       ├── __init__.py
│       ├── market_agent.py    # Main LangGraph agent
│       ├── nodes.py          # Workflow nodes (parse, gather, analyze, report)
│       ├── state.py          # Agent state management
│       └── tools.py          # MCP server integration tools
├── market_analysis/          # MCP Server (existing)
│   ├── main.py              # MCP server entry point
│   ├── clients/             # Census API client
│   ├── services/            # Business logic
│   ├── models/              # Data models
│   └── utils/               # Utilities
├── cli.py                   # Command line interface
├── start_both.py           # Start server + agent together
├── test_cli.py             # Test suite with mock data
├── requirements.txt        # Dependencies
└── pyproject.toml         # Project configuration
```

## Features

### MCP Server
- Comprehensive US demographic data from Census ACS API
- County, state, and national level analysis
- Population, age, income, race, and ethnicity data
- Both 1-year and 5-year ACS estimates

### LangGraph Agent
- **Parse Query**: Extracts locations and analysis requirements from natural language
- **Gather Data**: Retrieves demographic data for specified locations
- **Analyze Data**: Identifies patterns, trends, and insights
- **Generate Report**: Creates business recommendations and market opportunities

## Quick Start

### 1. Install Dependencies

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -r requirements.txt
```

### 2. Set up Census API Key (Optional)

```bash
export CENSUS_API_KEY="your_api_key_here"
```

### 3. Test with Mock Data

```bash
# Run test suite
python test_cli.py

# Interactive testing
python test_cli.py --interactive

# Quick demo
python test_cli.py --quick
```

### 4. Use the CLI

```bash
# Single analysis
python cli.py "Analyze Travis County, Texas for retail expansion"

# Interactive mode
python cli.py --interactive

# With verbose output
python cli.py --query "Compare California and Texas demographics" --verbose

# Using mock data (no MCP server needed)
python cli.py --mock "National age distribution analysis"
```

### 5. Start Complete System

```bash
# Start both MCP server and agent together
python start_both.py
```

## Example Queries

- "Analyze Travis County, Texas for retail business expansion"
- "Compare demographics between California and Texas for real estate investment"
- "What are the national age demographics for healthcare services targeting seniors?"
- "Population and income analysis for restaurant chain expansion in Florida"
- "Demographic trends in Cook County, Illinois for tech startup market research"

## Agent Workflow

1. **Parse User Query**: Extracts locations (counties, states, national) and analysis requirements (population, age, income, etc.)

2. **Gather Data**: Uses MCP server tools to fetch demographic data for all specified locations

3. **Analyze Data**: Identifies patterns such as:
   - Population growth/decline trends
   - Age distribution insights
   - Income level analysis
   - Location comparisons

4. **Generate Report**: Creates business recommendations including:
   - Executive summary
   - Key findings
   - Detailed analysis
   - Business recommendations
   - Market opportunities

## Development

### Testing
```bash
# Run all tests with mock data
python test_cli.py

# Interactive test mode
python test_cli.py --interactive
```

### Mock vs Live Data
- Mock tools provide realistic test data without requiring MCP server
- Live tools connect to the actual MCP server for real Census data
- Use `--mock` flag in CLI for testing without server setup

## Dependencies

- **fastmcp**: MCP server framework
- **langgraph**: Agent workflow framework
- **httpx**: HTTP client for API calls
- **python-dotenv**: Environment variable management

## License

MIT License
