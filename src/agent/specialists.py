"""
Specialist agents for focused market analysis tasks.

Each specialist focuses on a specific domain and can work independently
or in parallel with other specialists.
"""

import logging
from typing import Dict, Any, List
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

try:
    from .state import MarketAnalysisState
    from .tools import MCPMarketAnalysisClient, serialize_to_dict
except ImportError:
    from state import MarketAnalysisState
    from tools import MCPMarketAnalysisClient, serialize_to_dict

logger = logging.getLogger(__name__)


class BaseSpecialist:
    """Base class for all specialist agents."""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

    async def can_handle(self, query: str, data_types: List[str]) -> bool:
        """Determine if this specialist can handle the given query."""
        raise NotImplementedError

    async def execute(self, state: MarketAnalysisState, mcp_client: MCPMarketAnalysisClient) -> Dict[str, Any]:
        """Execute specialist tasks and return results."""
        raise NotImplementedError


class DemographicsSpecialist(BaseSpecialist):
    """
    Specialist for demographic data analysis.
    Handles: population, age, gender, race, household composition
    """

    def __init__(self):
        super().__init__(
            name="Demographics Specialist",
            description="Expert in population demographics including age, gender, race, and household data"
        )
        self.keywords = [
            "population", "age", "gender", "race", "ethnicity", "household",
            "demographic", "residents", "people", "families", "seniors",
            "children", "adults", "diversity", "composition"
        ]

    async def can_handle(self, query: str, data_types: List[str]) -> bool:
        """Check if query involves demographic data."""
        query_lower = query.lower()

        # Check for demographic keywords
        has_keywords = any(keyword in query_lower for keyword in self.keywords)

        # Check requested data types
        demographic_types = {"age", "gender", "race", "population"}
        has_data_types = bool(demographic_types.intersection(set(data_types)))

        return has_keywords or has_data_types

    async def execute(self, state: MarketAnalysisState, mcp_client: MCPMarketAnalysisClient) -> Dict[str, Any]:
        """Gather and analyze demographic data."""
        logger.info(f"{self.name}: Gathering demographic data")

        results = {
            "specialist": self.name,
            "data": {},
            "insights": "",
            "locations": []
        }

        try:
            # Gather demographic data for each location
            for location_info in state["parsed_locations"]:
                location = location_info["name"]
                geography_type = location_info.get("geography_type", "auto")

                logger.info(f"{self.name}: Fetching data for {location}")

                profile_data = await mcp_client.get_demographic_profile(
                    location=location,
                    geography_type=geography_type
                )

                if "error" not in profile_data:
                    results["data"][location] = profile_data
                    results["locations"].append(location)
                else:
                    logger.warning(f"{self.name}: Error for {location}: {profile_data['error']}")

            # Generate insights if we have data
            if results["data"]:
                insights_prompt = f"""
                As a Demographics Specialist, analyze this demographic data and provide key insights:

                Data: {serialize_to_dict(results['data'])}

                Focus on:
                - Population trends and patterns
                - Age distribution and implications
                - Diversity metrics
                - Household characteristics
                - Notable demographic features

                Provide concise, actionable insights.
                """

                response = await self.llm.ainvoke([HumanMessage(content=insights_prompt)])
                results["insights"] = response.content
                logger.info(f"{self.name}: Generated insights successfully")

        except Exception as e:
            logger.error(f"{self.name}: Error during execution: {e}")
            results["error"] = str(e)

        return results


class EconomicSpecialist(BaseSpecialist):
    """
    Specialist for economic data analysis.
    Handles: income, employment, poverty, housing costs, business data
    """

    def __init__(self):
        super().__init__(
            name="Economic Specialist",
            description="Expert in economic indicators including income, employment, and market conditions"
        )
        self.keywords = [
            "income", "salary", "wage", "earnings", "economic", "employment",
            "jobs", "unemployment", "poverty", "wealth", "afford", "cost",
            "price", "housing cost", "rent", "business", "market", "spending",
            "purchasing power", "median income", "per capita"
        ]

    async def can_handle(self, query: str, data_types: List[str]) -> bool:
        """Check if query involves economic data."""
        query_lower = query.lower()

        # Check for economic keywords
        has_keywords = any(keyword in query_lower for keyword in self.keywords)

        # Check requested data types
        economic_types = {"income", "employment", "poverty", "housing"}
        has_data_types = bool(economic_types.intersection(set(data_types)))

        return has_keywords or has_data_types

    async def execute(self, state: MarketAnalysisState, mcp_client: MCPMarketAnalysisClient) -> Dict[str, Any]:
        """Gather and analyze economic data."""
        logger.info(f"{self.name}: Gathering economic data")

        results = {
            "specialist": self.name,
            "data": {},
            "insights": "",
            "locations": []
        }

        try:
            # Gather economic data for each location
            for location_info in state["parsed_locations"]:
                location = location_info["name"]
                geography_type = location_info.get("geography_type", "auto")

                logger.info(f"{self.name}: Fetching data for {location}")

                # Get demographic profile which includes income data
                profile_data = await mcp_client.get_demographic_profile(
                    location=location,
                    geography_type=geography_type
                )

                if "error" not in profile_data:
                    # Extract economic indicators
                    economic_data = {}
                    if "income" in profile_data:
                        economic_data["income"] = profile_data["income"]
                    if "median_household_income" in profile_data:
                        economic_data["median_household_income"] = profile_data["median_household_income"]

                    results["data"][location] = economic_data
                    results["locations"].append(location)
                else:
                    logger.warning(f"{self.name}: Error for {location}: {profile_data['error']}")

            # Generate insights if we have data
            if results["data"]:
                insights_prompt = f"""
                As an Economic Specialist, analyze this economic data and provide key insights:

                Data: {serialize_to_dict(results['data'])}

                Focus on:
                - Income levels and distribution
                - Economic opportunities and challenges
                - Market purchasing power
                - Cost of living indicators
                - Economic trends and comparisons

                Provide concise, actionable insights.
                """

                response = await self.llm.ainvoke([HumanMessage(content=insights_prompt)])
                results["insights"] = response.content
                logger.info(f"{self.name}: Generated insights successfully")

        except Exception as e:
            logger.error(f"{self.name}: Error during execution: {e}")
            results["error"] = str(e)

        return results


class GeographicSpecialist(BaseSpecialist):
    """
    Specialist for geographic and location analysis.
    Handles: location resolution, regional patterns, geographic comparisons
    """

    def __init__(self):
        super().__init__(
            name="Geographic Specialist",
            description="Expert in location analysis, regional patterns, and geographic comparisons"
        )
        self.keywords = [
            "location", "region", "area", "county", "state", "city", "compare",
            "comparison", "versus", "vs", "between", "geographic", "regional",
            "spatial", "neighbor", "nearby", "surrounding", "district", "zone"
        ]

    async def can_handle(self, query: str, data_types: List[str]) -> bool:
        """Check if query involves geographic analysis."""
        query_lower = query.lower()

        # Check for geographic keywords
        has_keywords = any(keyword in query_lower for keyword in self.keywords)

        # Multi-location queries always need geographic analysis
        has_multiple_locations = len(data_types) > 0  # Will be enhanced with location count

        return has_keywords or has_multiple_locations

    async def execute(self, state: MarketAnalysisState, mcp_client: MCPMarketAnalysisClient) -> Dict[str, Any]:
        """Perform geographic analysis and comparisons."""
        logger.info(f"{self.name}: Performing geographic analysis")

        results = {
            "specialist": self.name,
            "data": {},
            "insights": "",
            "locations": []
        }

        try:
            # Resolve and validate locations
            for location_info in state["parsed_locations"]:
                location = location_info["name"]

                logger.info(f"{self.name}: Resolving location: {location}")

                resolved = await mcp_client.resolve_location(location)

                if resolved and "error" not in resolved:
                    results["data"][location] = {
                        "resolved_name": resolved.get("full_name", location),
                        "fips_code": resolved.get("fips_code"),
                        "geography_type": resolved.get("geography_type"),
                        "state": resolved.get("state")
                    }
                    results["locations"].append(location)
                else:
                    logger.warning(f"{self.name}: Could not resolve {location}")

            # gen geographic insights
            if results["data"]:
                insights_prompt = f"""
                As a Geographic Specialist, analyze these locations and provide insights:

                Locations: {serialize_to_dict(results['data'])}

                Focus on:
                - Location characteristics and context
                - Geographic relationships between locations
                - Regional patterns and implications
                - Spatial distribution insights
                - Comparative geographic features

                Provide concise, actionable insights.
                """

                response = await self.llm.ainvoke([HumanMessage(content=insights_prompt)])
                results["insights"] = response.content
                logger.info(f"{self.name}: Generated insights successfully")

        except Exception as e:
            logger.error(f"{self.name}: Error during execution: {e}")
            results["error"] = str(e)

        return results


# specialist agents
SPECIALISTS = {
    "demographics": DemographicsSpecialist,
    "economic": EconomicSpecialist,
    "geographic": GeographicSpecialist
}


def get_specialist(specialist_type: str) -> BaseSpecialist:
    """Factory function to create specialist instances."""
    specialist_class = SPECIALISTS.get(specialist_type.lower())
    if not specialist_class:
        raise ValueError(f"Unknown specialist type: {specialist_type}")
    return specialist_class()


def get_all_specialists() -> List[BaseSpecialist]:
    """Get instances of all available specialists."""
    return [specialist_class() for specialist_class in SPECIALISTS.values()]
