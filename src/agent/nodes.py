import json
import logging
from typing import Dict, Any, List
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

try:
    # Try relative imports first (when run as module)
    from .state import MarketAnalysisState
    from .tools import MCPMarketAnalysisClient, serialize_to_dict
    from .prompts import QUERY_PARSER_PROMPT, DATA_ANALYSIS_PROMPT, REPORT_GENERATION_PROMPT
except ImportError:
    # Fall back to absolute imports (when run directly)
    from state import MarketAnalysisState
    from tools import MCPMarketAnalysisClient, serialize_to_dict
    from prompts import QUERY_PARSER_PROMPT, DATA_ANALYSIS_PROMPT, REPORT_GENERATION_PROMPT

logger = logging.getLogger(__name__)


async def parse_query_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """Parse user query to extract locations and data requirements."""

    logger.info("Starting query parsing...")

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

        formatted_prompt = QUERY_PARSER_PROMPT.format(query=state["user_query"])

        response = await llm.ainvoke([HumanMessage(content=formatted_prompt)])

        response_content = response.content.strip()
        logger.debug(f"LLM response content: {response_content}")

        try:
            parsed_data = json.loads(response_content)
        except json.JSONDecodeError:
            logger.warning("Failed to parse JSON directly, attempting to extract JSON from response")

            import re
            json_match = re.search(r'\{.*\}', response_content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                logger.debug(f"Extracted JSON: {json_str}")
                parsed_data = json.loads(json_str)
            else:
                logger.error("No JSON found in response, using fallback parsing")
                parsed_data = _fallback_parse_query(state["user_query"])

        state["parsed_locations"] = [
            {
                "name": loc,
                "geography_type": parsed_data.get("geography_type", "county")
            }
            for loc in parsed_data.get("locations", [])
        ]

        state["requested_data_types"] = parsed_data.get("data_types", [])

        state["messages"].append(
            AIMessage(content=f"Parsed query: Found {len(state['parsed_locations'])} locations, requesting {len(state['requested_data_types'])} data types")
        )

        logger.info(f"Successfully parsed query: {len(state['parsed_locations'])} locations")

    except Exception as e:
        logger.error(f"Error parsing query: {e}")
        state["error"] = f"Failed to parse query: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error parsing query: {str(e)}"))

    return state


def _fallback_parse_query(query: str) -> Dict[str, Any]:
    """Fallback query parsing when LLM doesn't return valid JSON."""

    query_lower = query.lower()

    locations = []
    if "san francisco" in query_lower:
        locations.append("San Francisco County, CA")
    elif "los angeles" in query_lower:
        locations.append("Los Angeles County, CA")
    elif "new york" in query_lower:
        locations.append("New York County, NY")
    elif "miami" in query_lower:
        locations.append("Miami-Dade County, FL")
    elif "austin" in query_lower:
        locations.append("Travis County, TX")

    data_types = []
    if any(word in query_lower for word in ["income", "salary", "earnings"]):
        data_types.append("income")
    if any(word in query_lower for word in ["age", "elderly", "young"]):
        data_types.append("age")
    if any(word in query_lower for word in ["race", "racial", "ethnicity"]):
        data_types.append("race")
    if any(word in query_lower for word in ["gender", "male", "female"]):
        data_types.append("gender")
    if any(word in query_lower for word in ["population", "people", "residents"]):
        data_types.append("population")

    if not data_types:
        data_types = ["income", "age", "race", "gender", "population"]

    if not locations:
        locations = ["United States"]
        geography_type = "national"
    else:
        geography_type = "county"

    return {
        "locations": locations,
        "data_types": data_types,
        "geography_type": geography_type,
        "analysis_type": "demographic_analysis"
    }


async def gather_data_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """Gather demographic data for the parsed locations."""

    logger.info("Starting data gathering...")

    if state.get("error"):
        return state

    demographic_data = {}

    try:
        async with MCPMarketAnalysisClient() as mcp_client:
            for location_info in state["parsed_locations"]:
                location = location_info["name"]
                geography_type = location_info.get("geography_type", "county")

                logger.info(f"Gathering data for {location} at {geography_type} level")

                resolved_location = await mcp_client.resolve_location(location)

                if "error" in resolved_location:
                    logger.warning(f"Could not resolve location {location}: {resolved_location['error']}")
                    continue

                standardized_location = resolved_location.get("full_name", location)

                data_params = {
                    "include_income": "income" in state["requested_data_types"],
                    "include_race": "race" in state["requested_data_types"],
                    "include_age": "age" in state["requested_data_types"],
                    "include_gender": "gender" in state["requested_data_types"]
                }

                profile_data = await mcp_client.get_demographic_profile(
                    location=standardized_location,
                    geography_type=geography_type,
                    **data_params
                )

                if "error" not in profile_data:
                    demographic_data[standardized_location] = profile_data
                else:
                    logger.warning(f"Error getting data for {location}: {profile_data['error']}")

        state["raw_demographic_data"] = demographic_data

        locations_count = len(demographic_data)
        state["messages"].append(
            AIMessage(content=f"Successfully gathered demographic data for {locations_count} locations")
        )

        logger.info(f"Data gathering completed for {locations_count} locations")

    except Exception as e:
        logger.error(f"Error gathering data: {e}")
        state["error"] = f"Failed to gather data: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error gathering data: {str(e)}"))

    return state


async def analyze_data_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """Analyze gathered demographic data and generate insights."""

    logger.info("Starting data analysis...")

    if state.get("error") or not state.get("raw_demographic_data"):
        return state

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

        locations_list = list(state["raw_demographic_data"].keys())

        # Use robust serializer to convert any objects to JSON-serializable format
        serializable_data = serialize_to_dict(state["raw_demographic_data"])
        demographic_data_str = json.dumps(serializable_data, indent=2)

        formatted_prompt = DATA_ANALYSIS_PROMPT.format(
            demographic_data=demographic_data_str,
            locations=", ".join(locations_list)
        )

        response = await llm.ainvoke([HumanMessage(content=formatted_prompt)])

        insights = response.content

        state["analysis_insights"] = {
            "raw_insights": insights,
            "locations_analyzed": locations_list,
            "data_types_analyzed": state["requested_data_types"]
        }

        state["messages"].append(
            AIMessage(content="Completed demographic data analysis with insights and patterns")
        )

        logger.info("Data analysis completed successfully")

    except Exception as e:
        logger.error(f"Error analyzing data: {e}")
        state["error"] = f"Failed to analyze data: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error analyzing data: {str(e)}"))

    return state


async def generate_report_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """Generate final market analysis report."""

    logger.info("Starting report generation...")

    if state.get("error") or not state.get("analysis_insights"):
        return state

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.2)

        insights = state["analysis_insights"]["raw_insights"]
        locations = state["analysis_insights"]["locations_analyzed"]
        data_types = state["requested_data_types"]

        formatted_prompt = REPORT_GENERATION_PROMPT.format(
            insights=insights,
            locations=", ".join(locations),
            data_types=", ".join(data_types)
        )

        response = await llm.ainvoke([HumanMessage(content=formatted_prompt)])

        state["final_report"] = response.content

        state["messages"].append(
            AIMessage(content="Market analysis report generated successfully")
        )

        logger.info("Report generation completed")

    except Exception as e:
        logger.error(f"Error generating report: {e}")
        state["error"] = f"Failed to generate report: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error generating report: {str(e)}"))

    return state
