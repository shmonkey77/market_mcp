# Multi-Agent Market Analysis Architecture

## Overview

The market analysis system now uses a multi-agent architecture with specialized agents that work in parallel to provide comprehensive market insights.

## Architecture

```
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
```

## Components

### 1. Router Agent (`parse_and_route_node`)
- **Purpose**: Intelligently routes queries to appropriate specialists
- **Responsibilities**:
  - Parses user queries to extract locations and data requirements
  - Determines which specialists are needed based on query content
  - Activates only relevant specialists for efficiency

### 2. Specialist Agents (Parallel Execution)

#### Demographics Specialist
- **Handles**: Population, age, gender, race, household composition
- **Keywords**: population, age, gender, race, ethnicity, household, demographic
- **Data Sources**: Census demographic profiles

#### Economic Specialist
- **Handles**: Income, employment, poverty, housing costs
- **Keywords**: income, salary, wage, economic, employment, jobs, poverty, cost
- **Data Sources**: Census income and economic indicators

#### Geographic Specialist
- **Handles**: Location resolution, regional patterns, geographic comparisons
- **Keywords**: location, region, area, county, state, compare, geographic
- **Data Sources**: Location resolution service, geographic metadata

### 3. Analysis Agent (`synthesize_analysis_node`)
- **Purpose**: Synthesizes insights from all specialists
- **Responsibilities**:
  - Identifies common patterns across specialists
  - Finds correlations between different data domains
  - Highlights key insights that answer the user's query
  - Notes contradictions or areas needing clarification

### 4. Report Generator (`generate_final_report_node`)
- **Purpose**: Creates comprehensive market analysis reports
- **Responsibilities**:
  - Generates structured professional reports
  - Integrates insights from all specialists
  - Provides actionable recommendations

## Key Features

### Dynamic Specialist Activation
- Only necessary specialists are activated based on query analysis
- Reduces unnecessary API calls and processing time
- Improves response relevance

### Parallel Execution
- All activated specialists run simultaneously using `asyncio.gather()`
- Significantly reduces total execution time
- Each specialist works independently with the MCP server

### Intelligent Synthesis
- Analysis agent identifies cross-domain patterns
- Correlates demographic, economic, and geographic insights
- Provides holistic understanding beyond individual specialist outputs

### Robust Error Handling
- Each specialist can fail independently without breaking the workflow
- Errors are logged and tracked in specialist results
- System continues with successful specialist data

## File Structure

```
src/agent/
├── market_agent.py          # Main agent orchestrator
├── state.py                 # State management with multi-agent fields
├── specialists.py           # Specialist agent classes
├── multi_agent_nodes.py     # Multi-agent workflow nodes
├── tools.py                 # MCP client and utilities
├── prompts.py               # LLM prompts
└── nodes.py                 # Legacy single-agent nodes (kept for compatibility)
```

## Usage

### Running the Agent

```python
from src.agent.market_agent import create_market_agent

# Create agent
agent = await create_market_agent()

# Run analysis
result = await agent.analyze_market("Get me median income for Santa Clara County, California")

# View workflow diagram
print(agent.get_workflow_diagram())
```

### Test Script

```bash
# Start MCP server
uv run python market_analysis/main.py &

# Run test
uv run python test_multi_agent.py
```

## State Management

The `MarketAnalysisState` now includes:

```python
{
    "messages": [...],
    "user_query": str,
    "parsed_locations": [...],  # [{"name": "...", "geography_type": "..."}]
    "requested_data_types": [...],
    "active_specialists": [...],  # List of activated specialist names
    "specialist_results": {...},  # Results from each specialist
    "raw_demographic_data": {...},  # Aggregated data (backwards compatible)
    "analysis_insights": {...},
    "final_report": str,
    "error": Optional[str]
}
```

## Benefits

1. **Scalability**: Easy to add new specialists without modifying existing code
2. **Performance**: Parallel execution reduces total processing time
3. **Modularity**: Each specialist is self-contained and testable
4. **Intelligence**: Router dynamically selects relevant specialists
5. **Robustness**: Graceful degradation when specialists fail
6. **Maintainability**: Clear separation of concerns

## Future Enhancements

- Add more specialists (e.g., Education, Healthcare, Transportation)
- Implement specialist prioritization based on confidence scores
- Add caching layer for frequently requested data
- Support for conditional specialist dependencies
- Real-time streaming of specialist results to user
