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
                # Get query context for focused analysis
                primary_focus = state.get("primary_focus", "general_market")
                specific_questions = state.get("specific_questions", [])
                
                insights_prompt = f"""
                As a Demographics Specialist, analyze this demographic data with focus on the user's specific query.

                User Query: {state['user_query']}
                Primary Focus: {primary_focus}
                Specific Questions: {specific_questions}

                Data: {serialize_to_dict(results['data'])}

                Provide insights that directly relate to the user's query and focus area:
                - Answer any demographic-related questions from the specific_questions list
                - Highlight demographic patterns most relevant to {primary_focus}
                - Focus on population characteristics that impact the user's area of interest
                - Provide actionable demographic insights for the query context

                Keep insights concise and directly relevant to the user's needs.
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
        """Gather and analyze comprehensive economic data."""
        logger.info(f"{self.name}: Gathering comprehensive economic data")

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

                logger.info(f"{self.name}: Fetching comprehensive data for {location}")

                economic_data = {
                    "location": location,
                    "income": {},
                    "employment": {},
                    "industries": {},
                    "business_metrics": {}
                }

                # 1. Get demographic profile (includes income data)
                profile_data = await mcp_client.get_demographic_profile(
                    location=location,
                    geography_type=geography_type
                )

                if "error" not in profile_data:
                    if "income" in profile_data:
                        economic_data["income"] = profile_data["income"]
                    if "median_household_income" in profile_data:
                        economic_data["median_household_income"] = profile_data["median_household_income"]

                # 2. Get employment statistics (BLS data)
                try:
                    employment_stats = await mcp_client.get_employment_statistics(
                        location=location,
                        years=5
                    )
                    if "error" not in employment_stats:
                        economic_data["employment"] = {
                            "labor_force": employment_stats.get("labor_force", {}),
                            "employed": employment_stats.get("employed", {}),
                            "unemployed": employment_stats.get("unemployed", {}),
                            "unemployment_rate": employment_stats.get("unemployment_rate", {})
                        }
                        logger.info(f"{self.name}: Got employment stats for {location}")
                except Exception as e:
                    logger.warning(f"{self.name}: Could not fetch employment stats: {e}")

                # 3. Get top industries (CBP data)
                try:
                    top_industries = await mcp_client.get_top_industries(
                        location=location,
                        year=2021,
                        top_n=20,
                        sort_by="employment"
                    )
                    if "error" not in top_industries:
                        economic_data["industries"]["top_by_employment"] = top_industries.get("top_industries", [])
                        economic_data["business_metrics"]["total_establishments"] = top_industries.get("total_establishments", 0)
                        economic_data["business_metrics"]["total_employment"] = top_industries.get("total_employment", 0)
                        economic_data["business_metrics"]["total_payroll"] = top_industries.get("total_payroll", 0)
                        logger.info(f"{self.name}: Got top industries for {location}")
                except Exception as e:
                    logger.warning(f"{self.name}: Could not fetch top industries: {e}")

                # 4. Get industry breakdown by sector
                try:
                    industry_breakdown = await mcp_client.get_industry_breakdown(
                        location=location,
                        year=2021,
                        naics_level=2
                    )
                    if "error" not in industry_breakdown:
                        economic_data["industries"]["sector_breakdown"] = industry_breakdown.get("industries", [])
                        logger.info(f"{self.name}: Got industry breakdown for {location}")
                except Exception as e:
                    logger.warning(f"{self.name}: Could not fetch industry breakdown: {e}")

                results["data"][location] = economic_data
                results["locations"].append(location)

            # Generate comprehensive insights if we have data
            if results["data"]:
                # Get query context for focused analysis
                primary_focus = state.get("primary_focus", "general_market")
                specific_questions = state.get("specific_questions", [])
                
                insights_prompt = f"""
                As an Economic Specialist, analyze this economic data with focus on the user's specific query.

                User Query: {state['user_query']}
                Primary Focus: {primary_focus}
                Specific Questions: {specific_questions}

                Data: {serialize_to_dict(results['data'])}

                Provide economic analysis that directly addresses the user's query:
                - Answer any economic-related questions from the specific_questions list
                - Focus on economic factors most relevant to {primary_focus}
                - If query is industry-specific (like agriculture), emphasize that industry's economic profile
                - Highlight labor market, income, and business metrics relevant to the user's interests
                - Identify economic opportunities and challenges specific to the query context

                Include specific numbers, percentages, and actionable economic insights.
                Keep analysis focused and directly relevant to the user's needs.
                """

                response = await self.llm.ainvoke([HumanMessage(content=insights_prompt)])
                results["insights"] = response.content
                logger.info(f"{self.name}: Generated comprehensive insights successfully")

        except Exception as e:
            logger.error(f"{self.name}: Error during execution: {e}")
            results["error"] = str(e)

        return results


class DiscoverySpecialist(BaseSpecialist):
    """
    Specialist for discovering datasets on data.gov.
    Handles: unfamiliar topics, dataset discovery, data exploration
    """

    def __init__(self):
        super().__init__(
            name="Discovery Specialist",
            description="Expert in discovering federal and public datasets beyond core data sources"
        )
        self.discovery_keywords = [
            "what data", "what datasets", "available data", "find data",
            "search for", "data about", "datasets about", "what information"
        ]
        self.unfamiliar_topics = [
            "agriculture", "farming", "crops", "livestock",
            "federal contracts", "contracts", "procurement",
            "crime", "safety", "police",
            "education", "schools",
            "health", "healthcare", "hospitals",
            "environment", "pollution", "emissions",
            "transportation", "roads", "traffic",
            "housing", "real estate",
            "energy", "utilities"
        ]

    async def can_handle(self, query: str, data_types: List[str]) -> bool:
        """Check if query requires data.gov discovery."""
        query_lower = query.lower()

        # Explicit discovery queries
        has_discovery_keywords = any(keyword in query_lower for keyword in self.discovery_keywords)

        # Unfamiliar topics not in core data
        has_unfamiliar_topic = any(topic in query_lower for topic in self.unfamiliar_topics)

        # Core topics that should NOT trigger discovery
        core_topics = [
            "demographics", "population", "age", "gender", "race", "ethnicity",
            "income", "median income", "household income",
            "employment", "unemployment", "labor force", "jobs",
            "business", "businesses", "establishments", "industry", "industries"
        ]
        has_only_core = any(topic in query_lower for topic in core_topics) and not has_discovery_keywords

        # Trigger discovery if: has discovery keywords OR has unfamiliar topic AND not core-only
        return (has_discovery_keywords or has_unfamiliar_topic) and not has_only_core

    async def execute(self, state: MarketAnalysisState, mcp_client: MCPMarketAnalysisClient) -> Dict[str, Any]:
        """Search data.gov for relevant datasets."""
        logger.info(f"{self.name}: Searching for datasets on data.gov")

        results = {
            "specialist": self.name,
            "data": {},
            "insights": "",
            "locations": []
        }

        try:
            # Extract search topics from query
            query = state['user_query']

            # Search for each location
            for location_info in state["parsed_locations"]:
                location = location_info["name"]
                results["locations"].append(location)

                logger.info(f"{self.name}: Searching data.gov for {query} in {location}")

                # Perform search
                search_results = await mcp_client.search_datagov(
                    query=query,
                    location=location,
                    max_results=10
                )

                if "error" not in search_results:
                    results["data"][location] = search_results
                    logger.info(f"{self.name}: Found {search_results.get('total_count', 0)} datasets for {location}")
                else:
                    logger.warning(f"{self.name}: Error searching for {location}: {search_results['error']}")

            # If no locations, do a general search
            if not state["parsed_locations"]:
                logger.info(f"{self.name}: Performing general search for: {query}")

                search_results = await mcp_client.search_datagov(
                    query=query,
                    location=None,
                    max_results=10
                )

                if "error" not in search_results:
                    results["data"]["general"] = search_results
                    logger.info(f"{self.name}: Found {search_results.get('total_count', 0)} datasets")

            # Generate insights about discovered datasets
            if results["data"]:
                primary_focus = state.get("primary_focus", "data discovery")
                specific_questions = state.get("specific_questions", [])

                insights_prompt = f"""
                As a Discovery Specialist, analyze these dataset search results to help the user find relevant data sources.

                User Query: {state['user_query']}
                Primary Focus: {primary_focus}
                Specific Questions: {specific_questions}

                Search Results: {serialize_to_dict(results['data'])}

                Provide a discovery report that:
                - Summarizes the types of datasets found
                - Highlights the most relevant datasets for the user's query
                - Notes which datasets have API access for programmatic use
                - Identifies the key government agencies providing this data
                - Suggests which datasets would be most valuable for the user's needs
                - Answers any dataset-related questions from the specific_questions list

                Format as a helpful guide to the discovered data sources.
                """

                response = await self.llm.ainvoke([HumanMessage(content=insights_prompt)])
                results["insights"] = response.content
                logger.info(f"{self.name}: Generated discovery insights successfully")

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

            # Generate geographic insights
            if results["data"]:
                # Get query context for focused analysis
                primary_focus = state.get("primary_focus", "general_market")
                specific_questions = state.get("specific_questions", [])
                
                insights_prompt = f"""
                As a Geographic Specialist, analyze these locations with focus on the user's specific query.

                User Query: {state['user_query']}
                Primary Focus: {primary_focus}
                Specific Questions: {specific_questions}

                Locations: {serialize_to_dict(results['data'])}

                Provide geographic analysis that directly addresses the user's query:
                - Answer any location-related questions from the specific_questions list
                - Focus on geographic factors most relevant to {primary_focus}
                - Highlight location characteristics that impact the user's area of interest
                - Provide regional context and comparisons relevant to the query
                - Identify geographic advantages or challenges for the user's focus area

                Keep insights concise and directly relevant to the user's needs.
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
    "geographic": GeographicSpecialist,
    "discovery": DiscoverySpecialist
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
