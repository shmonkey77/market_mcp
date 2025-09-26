"""
Node implementations for the Market Analysis Agent workflow.
"""

import re
import logging
from typing import Dict, Any, List
from .state import AgentState, LocationInfo, AnalysisRequirement
from .tools import MCPTools

logger = logging.getLogger(__name__)

class MarketAnalysisNodes:
    """Node implementations for the market analysis workflow."""
    
    def __init__(self, mcp_tools: MCPTools):
        """
        Initialize nodes with MCP tools.
        
        Args:
            mcp_tools: Tools for interacting with MCP server
        """
        self.mcp_tools = mcp_tools
    
    async def parse_user_query(self, state: AgentState) -> AgentState:
        """
        Node 1: Parse user query to extract locations and analysis requirements.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with parsed information
        """
        query = state["user_query"]
        logger.info(f"Parsing user query: {query}")
        
        try:
            # Extract locations (counties, states, regions)
            locations = self._extract_locations(query)
            
            # Extract analysis requirements
            analysis_requirements = self._extract_analysis_requirements(query)
            
            # Extract business context
            context = self._extract_context(query)
            
            state["locations"] = locations
            state["analysis_requirements"] = analysis_requirements
            state["context"] = context
            state["processing_notes"] = state.get("processing_notes", [])
            state["processing_notes"].append(f"Parsed query: found {len(locations)} locations, {len(analysis_requirements)} requirements")
            
            logger.info(f"Query parsed successfully: {len(locations)} locations, {len(analysis_requirements)} requirements")
            
        except Exception as e:
            error_msg = f"Error parsing user query: {str(e)}"
            logger.error(error_msg)
            state["errors"] = state.get("errors", [])
            state["errors"].append(error_msg)
        
        return state
    
    async def gather_data(self, state: AgentState) -> AgentState:
        """
        Node 2: Gather available demographic data for the listed areas.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with gathered demographic data
        """
        locations = state.get("locations", [])
        logger.info(f"Gathering data for {len(locations)} locations")
        
        try:
            # Use MCP tools to gather data for all locations
            demographic_data = await self.mcp_tools.gather_location_data(locations)
            
            state["demographic_data"] = demographic_data
            state["processing_notes"] = state.get("processing_notes", [])
            state["processing_notes"].append(f"Gathered data for {len(demographic_data)} locations")
            
            # Check for any errors in data gathering
            errors = []
            for location, data in demographic_data.items():
                if isinstance(data, dict) and "error" in data:
                    errors.append(f"Failed to get data for {location}: {data['error']}")
            
            if errors:
                state["errors"] = state.get("errors", [])
                state["errors"].extend(errors)
            
            logger.info(f"Data gathering completed for {len(demographic_data)} locations")
            
        except Exception as e:
            error_msg = f"Error gathering demographic data: {str(e)}"
            logger.error(error_msg)
            state["errors"] = state.get("errors", [])
            state["errors"].append(error_msg)
            state["demographic_data"] = {}
        
        return state
    
    async def analyze_data(self, state: AgentState) -> AgentState:
        """
        Node 3: Analyze data to identify patterns, trends, and observations.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with analysis insights
        """
        demographic_data = state.get("demographic_data", {})
        analysis_requirements = state.get("analysis_requirements", [])
        logger.info(f"Analyzing data for {len(demographic_data)} locations")
        
        try:
            insights = []
            key_findings = []
            
            # Analyze population trends
            population_insights = self._analyze_population_data(demographic_data)
            insights.extend(population_insights)
            
            # Analyze age distribution
            age_insights = self._analyze_age_distribution(demographic_data)
            insights.extend(age_insights)
            
            # Analyze income data
            income_insights = self._analyze_income_data(demographic_data)
            insights.extend(income_insights)
            
            # Compare locations if multiple
            if len(demographic_data) > 1:
                comparison_insights = self._compare_locations(demographic_data)
                insights.extend(comparison_insights)
            
            # Extract key findings (top insights)
            key_findings = self._extract_key_findings(insights, analysis_requirements)
            
            state["insights"] = insights
            state["key_findings"] = key_findings
            state["processing_notes"] = state.get("processing_notes", [])
            state["processing_notes"].append(f"Generated {len(insights)} insights and {len(key_findings)} key findings")
            
            logger.info(f"Analysis completed: {len(insights)} insights, {len(key_findings)} key findings")
            
        except Exception as e:
            error_msg = f"Error analyzing data: {str(e)}"
            logger.error(error_msg)
            state["errors"] = state.get("errors", [])
            state["errors"].append(error_msg)
            state["insights"] = []
            state["key_findings"] = []
        
        return state
    
    async def generate_report(self, state: AgentState) -> AgentState:
        """
        Node 4: Generate business recommendations report based on analysis.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with final report
        """
        insights = state.get("insights", [])
        key_findings = state.get("key_findings", [])
        context = state.get("context", "")
        locations = state.get("locations", [])
        
        logger.info("Generating business recommendations report")
        
        try:
            report_sections = []
            
            # Executive Summary
            exec_summary = self._generate_executive_summary(key_findings, locations)
            report_sections.append(f"## Executive Summary\n\n{exec_summary}")
            
            # Key Findings
            if key_findings:
                findings_section = "## Key Findings\n\n"
                for i, finding in enumerate(key_findings, 1):
                    findings_section += f"{i}. {finding}\n"
                report_sections.append(findings_section)
            
            # Detailed Analysis
            if insights:
                analysis_section = "## Detailed Analysis\n\n"
                for insight in insights:
                    analysis_section += f"• {insight}\n"
                report_sections.append(analysis_section)
            
            # Business Recommendations
            recommendations = self._generate_recommendations(key_findings, context, locations)
            if recommendations:
                rec_section = "## Business Recommendations\n\n"
                for i, rec in enumerate(recommendations, 1):
                    rec_section += f"{i}. {rec}\n"
                report_sections.append(rec_section)
            
            # Market Opportunities
            opportunities = self._identify_opportunities(key_findings, context)
            if opportunities:
                opp_section = "## Market Opportunities\n\n"
                for opp in opportunities:
                    opp_section += f"• {opp}\n"
                report_sections.append(opp_section)
            
            report = "\n\n".join(report_sections)
            
            state["report"] = report
            state["processing_notes"] = state.get("processing_notes", [])
            state["processing_notes"].append("Generated comprehensive business report")
            
            logger.info("Report generation completed successfully")
            
        except Exception as e:
            error_msg = f"Error generating report: {str(e)}"
            logger.error(error_msg)
            state["errors"] = state.get("errors", [])
            state["errors"].append(error_msg)
            state["report"] = "Error generating report. Please check the logs for details."
        
        return state
    
    def _extract_locations(self, query: str) -> List[str]:
        """Extract location names from the query."""
        locations = []
        
        # Look for county patterns
        county_pattern = r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+County,?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
        county_matches = re.findall(county_pattern, query)
        for county, state in county_matches:
            locations.append(f"{county} County, {state}")
        
        # Look for state names
        states = [
            'Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California', 'Colorado', 'Connecticut',
            'Delaware', 'Florida', 'Georgia', 'Hawaii', 'Idaho', 'Illinois', 'Indiana', 'Iowa',
            'Kansas', 'Kentucky', 'Louisiana', 'Maine', 'Maryland', 'Massachusetts', 'Michigan',
            'Minnesota', 'Mississippi', 'Missouri', 'Montana', 'Nebraska', 'Nevada', 'New Hampshire',
            'New Jersey', 'New Mexico', 'New York', 'North Carolina', 'North Dakota', 'Ohio',
            'Oklahoma', 'Oregon', 'Pennsylvania', 'Rhode Island', 'South Carolina', 'South Dakota',
            'Tennessee', 'Texas', 'Utah', 'Vermont', 'Virginia', 'Washington', 'West Virginia',
            'Wisconsin', 'Wyoming'
        ]
        
        for state in states:
            if state.lower() in query.lower() and state not in [loc.split(',')[-1].strip() for loc in locations]:
                locations.append(state)
        
        # Look for national indicators
        national_terms = ['national', 'united states', 'us', 'usa', 'country', 'nationwide']
        if any(term in query.lower() for term in national_terms):
            locations.append('United States')
        
        return locations if locations else ['United States']  # Default to national if no locations found
    
    def _extract_analysis_requirements(self, query: str) -> List[str]:
        """Extract what type of analysis is needed from the query."""
        requirements = []
        
        # Demographics keywords
        if any(term in query.lower() for term in ['population', 'people', 'residents', 'demographic']):
            requirements.append('population_analysis')
        
        if any(term in query.lower() for term in ['age', 'young', 'old', 'elderly', 'children', 'adult']):
            requirements.append('age_distribution')
        
        if any(term in query.lower() for term in ['income', 'salary', 'wage', 'earning', 'wealth', 'economic']):
            requirements.append('income_analysis')
        
        if any(term in query.lower() for term in ['race', 'ethnicity', 'diversity', 'hispanic', 'latino']):
            requirements.append('racial_composition')
        
        if any(term in query.lower() for term in ['compare', 'comparison', 'versus', 'vs', 'difference']):
            requirements.append('comparative_analysis')
        
        if any(term in query.lower() for term in ['trend', 'change', 'growth', 'decline', 'over time']):
            requirements.append('trend_analysis')
        
        if any(term in query.lower() for term in ['market', 'business', 'opportunity', 'investment', 'target']):
            requirements.append('market_opportunity')
        
        return requirements if requirements else ['general_analysis']
    
    def _extract_context(self, query: str) -> str:
        """Extract business context from the query."""
        context_indicators = {
            'retail': ['store', 'shop', 'retail', 'customer', 'consumer'],
            'real_estate': ['housing', 'property', 'real estate', 'development', 'construction'],
            'healthcare': ['health', 'medical', 'hospital', 'clinic', 'care'],
            'education': ['school', 'education', 'university', 'college', 'student'],
            'restaurant': ['restaurant', 'food', 'dining', 'cafe', 'eatery'],
            'technology': ['tech', 'software', 'digital', 'startup', 'innovation'],
            'finance': ['bank', 'financial', 'investment', 'loan', 'credit']
        }
        
        query_lower = query.lower()
        for context, keywords in context_indicators.items():
            if any(keyword in query_lower for keyword in keywords):
                return context.replace('_', ' ').title()
        
        return "General Business Analysis"
    
    def _analyze_population_data(self, data: Dict[str, Any]) -> List[str]:
        """Analyze population data for insights."""
        insights = []
        
        for location, demo_data in data.items():
            if "error" in demo_data:
                continue
                
            pop_data = demo_data.get('population', {}).get('total', {})
            if pop_data:
                acs_5yr = pop_data.get('acs_5yr', 0)
                acs_1yr = pop_data.get('acs_1yr', 0)
                
                if acs_5yr and acs_1yr:
                    growth = ((acs_1yr - acs_5yr) / acs_5yr) * 100
                    if abs(growth) > 1:
                        direction = "growing" if growth > 0 else "declining"
                        insights.append(f"{location} has a {direction} population with {growth:.1f}% change from 5-year to 1-year estimates")
                
                if acs_1yr > 1000000:
                    insights.append(f"{location} is a major population center with over 1 million residents")
                elif acs_1yr > 500000:
                    insights.append(f"{location} is a significant population area with over 500,000 residents")
        
        return insights
    
    def _analyze_age_distribution(self, data: Dict[str, Any]) -> List[str]:
        """Analyze age distribution for insights."""
        insights = []
        
        for location, demo_data in data.items():
            if "error" in demo_data:
                continue
                
            age_data = demo_data.get('age', {})
            if age_data:
                # Calculate percentages if we have total population
                total_pop = demo_data.get('population', {}).get('total', {}).get('acs_1yr', 0)
                if total_pop:
                    under_18 = age_data.get('under_18', {}).get('acs_1yr', 0)
                    over_65 = age_data.get('65_and_over', {}).get('acs_1yr', 0)
                    
                    if under_18:
                        young_pct = (under_18 / total_pop) * 100
                        if young_pct > 25:
                            insights.append(f"{location} has a young population with {young_pct:.1f}% under 18")
                        elif young_pct < 18:
                            insights.append(f"{location} has an aging population with only {young_pct:.1f}% under 18")
                    
                    if over_65:
                        elderly_pct = (over_65 / total_pop) * 100
                        if elderly_pct > 20:
                            insights.append(f"{location} has a significant elderly population at {elderly_pct:.1f}% over 65")
        
        return insights
    
    def _analyze_income_data(self, data: Dict[str, Any]) -> List[str]:
        """Analyze income data for insights."""
        insights = []
        
        for location, demo_data in data.items():
            if "error" in demo_data:
                continue
                
            income_data = demo_data.get('income', {}).get('median_household', {})
            if income_data:
                median_income = income_data.get('acs_1yr', 0)
                if median_income:
                    if median_income > 80000:
                        insights.append(f"{location} has high median household income of ${median_income:,}")
                    elif median_income < 50000:
                        insights.append(f"{location} has lower median household income of ${median_income:,}")
                    else:
                        insights.append(f"{location} has moderate median household income of ${median_income:,}")
        
        return insights
    
    def _compare_locations(self, data: Dict[str, Any]) -> List[str]:
        """Compare multiple locations for insights."""
        insights = []
        
        # Compare population sizes
        populations = {}
        incomes = {}
        
        for location, demo_data in data.items():
            if "error" in demo_data:
                continue
                
            pop = demo_data.get('population', {}).get('total', {}).get('acs_1yr', 0)
            if pop:
                populations[location] = pop
                
            income = demo_data.get('income', {}).get('median_household', {}).get('acs_1yr', 0)
            if income:
                incomes[location] = income
        
        if len(populations) > 1:
            largest = max(populations, key=populations.get)
            smallest = min(populations, key=populations.get)
            ratio = populations[largest] / populations[smallest]
            insights.append(f"{largest} has {ratio:.1f}x the population of {smallest}")
        
        if len(incomes) > 1:
            highest_income = max(incomes, key=incomes.get)
            lowest_income = min(incomes, key=incomes.get)
            difference = incomes[highest_income] - incomes[lowest_income]
            insights.append(f"{highest_income} has ${difference:,} higher median income than {lowest_income}")
        
        return insights
    
    def _extract_key_findings(self, insights: List[str], requirements: List[str]) -> List[str]:
        """Extract the most important findings based on requirements."""
        # For now, return top 5 insights as key findings
        # In a more sophisticated implementation, this would prioritize based on requirements
        return insights[:5]
    
    def _generate_executive_summary(self, key_findings: List[str], locations: List[str]) -> str:
        """Generate executive summary."""
        location_str = ", ".join(locations)
        if not key_findings:
            return f"Analysis completed for {location_str}. No significant patterns identified in the available data."
        
        summary = f"Market analysis of {location_str} reveals several key demographic patterns. "
        summary += "The most significant findings include population trends, income distribution, and age demographics that present both opportunities and considerations for business strategy."
        
        return summary
    
    def _generate_recommendations(self, key_findings: List[str], context: str, locations: List[str]) -> List[str]:
        """Generate business recommendations based on findings."""
        recommendations = []
        
        if not key_findings:
            return ["Consider gathering additional demographic data to identify specific market opportunities."]
        
        # General recommendations based on common patterns
        if any("growing population" in finding.lower() for finding in key_findings):
            recommendations.append("Consider expansion opportunities in areas with growing populations")
        
        if any("high median household income" in finding.lower() for finding in key_findings):
            recommendations.append("Target premium products/services in high-income areas")
        
        if any("young population" in finding.lower() for finding in key_findings):
            recommendations.append("Develop marketing strategies targeting younger demographics")
        
        if any("elderly population" in finding.lower() for finding in key_findings):
            recommendations.append("Consider services tailored to senior citizens")
        
        # Context-specific recommendations
        if "retail" in context.lower():
            recommendations.append("Analyze foot traffic patterns and shopping behaviors in target areas")
        elif "real estate" in context.lower():
            recommendations.append("Focus development efforts in areas with population growth and income stability")
        elif "healthcare" in context.lower():
            recommendations.append("Plan service capacity based on age distribution and population density")
        
        return recommendations if recommendations else ["Develop targeted strategies based on demographic insights"]
    
    def _identify_opportunities(self, key_findings: List[str], context: str) -> List[str]:
        """Identify market opportunities based on findings."""
        opportunities = []
        
        if not key_findings:
            return []
        
        # Look for opportunity indicators in findings
        for finding in key_findings:
            if "growing" in finding.lower():
                opportunities.append("Market expansion potential in growing demographic areas")
            if "high income" in finding.lower():
                opportunities.append("Premium market segment opportunity")
            if "young population" in finding.lower():
                opportunities.append("Digital-first service and product opportunities")
            if "major population center" in finding.lower():
                opportunities.append("Scale advantages in high-density markets")
        
        return list(set(opportunities))  # Remove duplicates
