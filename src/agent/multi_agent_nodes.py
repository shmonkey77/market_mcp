"""
Multi-agent workflow nodes for market analysis.

Implements router-based specialist coordination.
"""

import asyncio
import json
import logging
from typing import Dict, Any, List
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

try:
    from .state import MarketAnalysisState
    from .specialists import get_all_specialists, get_specialist
    from .tools import MCPMarketAnalysisClient, serialize_to_dict
    from .prompts import QUERY_PARSER_PROMPT, REPORT_GENERATION_PROMPT
except ImportError:
    from state import MarketAnalysisState
    from specialists import get_all_specialists, get_specialist
    from tools import MCPMarketAnalysisClient, serialize_to_dict
    from prompts import QUERY_PARSER_PROMPT, REPORT_GENERATION_PROMPT

logger = logging.getLogger(__name__)


async def parse_and_route_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """
    Parse user query and route to appropriate specialists.
    This is the router agent.
    """
    logger.info("Router Agent: Parsing query and determining specialists...")

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0)

        # Parse the query
        formatted_prompt = QUERY_PARSER_PROMPT.format(
            query=state["user_query"]
        )

        response = await llm.ainvoke([HumanMessage(content=formatted_prompt)])

        # Parse JSON response
        logger.debug(f"Router Agent: LLM response: {response.content}")

        try:
            parsed_data = json.loads(response.content)
        except json.JSONDecodeError as e:
            # Try to extract JSON from markdown code blocks
            content = response.content.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            try:
                parsed_data = json.loads(content)
            except json.JSONDecodeError:
                logger.error(f"Router Agent: Could not parse JSON response: {response.content}")
                raise

        # Convert location strings to location dicts with metadata
        locations = parsed_data.get("locations", [])
        state["parsed_locations"] = [
            {"name": loc, "geography_type": parsed_data.get("geography_type", "auto")}
            if isinstance(loc, str) else loc
            for loc in locations
        ]
        state["requested_data_types"] = parsed_data.get("data_types", [])

        # Determine which specialists are needed
        specialists = get_all_specialists()
        active_specialists = []

        for specialist in specialists:
            can_handle = await specialist.can_handle(
                state["user_query"],
                state["requested_data_types"]
            )
            if can_handle:
                active_specialists.append(specialist.name)
                logger.info(f"Router Agent: Activating {specialist.name}")

        state["active_specialists"] = active_specialists

        # If no specialists selected, activate all as fallback
        if not active_specialists:
            logger.warning("Router Agent: No specialists selected, activating all")
            state["active_specialists"] = [s.name for s in specialists]

        state["messages"].append(
            AIMessage(
                content=f"Parsed query and activated {len(state['active_specialists'])} specialists: "
                        f"{', '.join(state['active_specialists'])}"
            )
        )

        logger.info(
            f"Router Agent: Parsed {len(state['parsed_locations'])} locations, "
            f"{len(state['requested_data_types'])} data types"
        )

    except Exception as e:
        logger.error(f"Router Agent: Error during parsing and routing: {e}")
        state["error"] = f"Failed to parse query: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error parsing query: {str(e)}"))

    return state


async def execute_specialists_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """
    Execute all active specialists in parallel.
    Each specialist gathers and analyzes its domain-specific data.
    """
    logger.info("Executing specialists in parallel...")

    if state.get("error") or not state.get("active_specialists"):
        return state

    try:
        async with MCPMarketAnalysisClient() as mcp_client:
            # Create tasks for all active specialists
            tasks = []
            specialist_names = []

            all_specialists = get_all_specialists()

            for specialist in all_specialists:
                if specialist.name in state["active_specialists"]:
                    logger.info(f"Launching {specialist.name}...")
                    task = specialist.execute(state, mcp_client)
                    tasks.append(task)
                    specialist_names.append(specialist.name)

            # Execute all specialists in parallel
            logger.info(f"Running {len(tasks)} specialists in parallel...")
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Store results
            state["specialist_results"] = {}
            successful_specialists = []

            for name, result in zip(specialist_names, results):
                if isinstance(result, Exception):
                    logger.error(f"{name}: Failed with exception: {result}")
                    state["specialist_results"][name] = {
                        "error": str(result),
                        "specialist": name
                    }
                else:
                    logger.info(f"{name}: Completed successfully")
                    state["specialist_results"][name] = result
                    successful_specialists.append(name)

            # Aggregate data 
            aggregated_data = {}
            for specialist_name, result in state["specialist_results"].items():
                if "data" in result and result["data"]:
                    aggregated_data.update(result["data"])

            state["raw_demographic_data"] = aggregated_data

            state["messages"].append(
                AIMessage(
                    content=f"Completed execution of {len(successful_specialists)} specialists: "
                            f"{', '.join(successful_specialists)}"
                )
            )

            logger.info(f"Specialist execution completed. {len(successful_specialists)} successful.")

    except Exception as e:
        logger.error(f"Error executing specialists: {e}")
        state["error"] = f"Failed to execute specialists: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error executing specialists: {str(e)}"))

    return state


async def synthesize_analysis_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """
    Synthesize insights from all specialists into a unified analysis.
    This is the analysis agent.
    """
    logger.info("Analysis Agent: Synthesizing specialist insights...")

    if state.get("error") or not state.get("specialist_results"):
        return state

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

        # Collect all specialist insights
        specialist_insights = []
        for specialist_name, result in state["specialist_results"].items():
            if "insights" in result and result["insights"]:
                specialist_insights.append({
                    "specialist": specialist_name,
                    "insights": result["insights"],
                    "locations": result.get("locations", [])
                })

        # create insights
        synthesis_prompt = f"""
        You are an Analysis Agent tasked with synthesizing insights from multiple specialist agents.

        User Query: {state['user_query']}

        Specialist Insights:
        {json.dumps(specialist_insights, indent=2)}

        Your task:
        1. Identify common patterns and themes across specialists
        2. Find correlations between different data domains (demographics, economics, geography)
        3. Highlight key insights that directly answer the user's query
        4. Note any contradictions or areas needing clarification
        5. Provide actionable conclusions

        Generate a comprehensive synthesis that integrates all specialist perspectives.
        """

        response = await llm.ainvoke([HumanMessage(content=synthesis_prompt)])

        state["analysis_insights"] = {
            "synthesis": response.content,
            "specialist_count": len(specialist_insights),
            "specialists_used": [s["specialist"] for s in specialist_insights],
            "locations_analyzed": list(set(
                loc for s in specialist_insights for loc in s.get("locations", [])
            ))
        }

        state["messages"].append(
            AIMessage(content="Synthesized insights from all specialists into unified analysis")
        )

        logger.info("Analysis synthesis completed successfully")

    except Exception as e:
        logger.error(f"Error synthesizing analysis: {e}")
        state["error"] = f"Failed to synthesize analysis: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error synthesizing analysis: {str(e)}"))

    return state


async def generate_final_report_node(state: MarketAnalysisState) -> MarketAnalysisState:
    """
    Generate final comprehensive market analysis report.
    This is the report generator.
    """
    logger.info("Report Generator: Creating final report...")

    if state.get("error") or not state.get("analysis_insights"):
        return state

    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

        # Prepare data for report
        locations_list = [loc["name"] for loc in state["parsed_locations"]]

        # Get specialist insights
        specialist_summaries = []
        for specialist_name, result in state["specialist_results"].items():
            if "insights" in result:
                specialist_summaries.append(f"\n{specialist_name}:\n{result['insights']}")

        formatted_prompt = REPORT_GENERATION_PROMPT.format(
            user_query=state["user_query"],
            locations=", ".join(locations_list),
            data_types=", ".join(state["requested_data_types"]),
            insights=state["analysis_insights"]["synthesis"],
            specialist_insights="\n".join(specialist_summaries)
        )

        response = await llm.ainvoke([HumanMessage(content=formatted_prompt)])

        state["final_report"] = response.content

        state["messages"].append(
            AIMessage(content="Generated comprehensive market analysis report")
        )

        logger.info("Report generation completed successfully")

    except Exception as e:
        logger.error(f"Error generating report: {e}")
        state["error"] = f"Failed to generate report: {str(e)}"
        state["messages"].append(AIMessage(content=f"Error generating report: {str(e)}"))

    return state
