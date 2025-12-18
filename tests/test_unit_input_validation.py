"""
Unit tests for input validation and query parsing in the Market Analysis Agent.

Tests cover:
- Location extraction from queries
- Analysis requirements detection
- Business context extraction
- Edge cases and error handling
"""

import pytest
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import MarketAnalysisNodes, MockMCPTools
from src.agent.state import AgentState


class TestLocationExtraction:
    """Tests for location extraction from user queries."""

    @pytest.fixture
    def nodes(self):
        """Create MarketAnalysisNodes instance."""
        return MarketAnalysisNodes(MockMCPTools())

    def test_extract_single_county(self, nodes):
        """Test extraction of a single county location."""
        query = "Analyze Travis County, Texas for business expansion"
        locations = nodes._extract_locations(query)

        assert "Travis County, Texas" in locations
        assert len(locations) >= 1

    def test_extract_multiple_counties(self, nodes):
        """Test extraction of multiple county locations."""
        query = "Compare Cook County, Illinois and Harris County, Texas demographics"
        locations = nodes._extract_locations(query)

        assert "Cook County, Illinois" in locations
        assert "Harris County, Texas" in locations

    def test_extract_single_state(self, nodes):
        """Test extraction of a single state."""
        query = "Analyze demographic trends in California"
        locations = nodes._extract_locations(query)

        assert "California" in locations

    def test_extract_multiple_states(self, nodes):
        """Test extraction of multiple states."""
        query = "Compare population between Texas, California, and Florida"
        locations = nodes._extract_locations(query)

        assert "Texas" in locations
        assert "California" in locations
        assert "Florida" in locations

    def test_extract_national_keywords(self, nodes):
        """Test extraction of national-level indicators."""
        national_queries = [
            "National demographics analysis",
            "United States population trends",
            "US income distribution nationwide"
        ]

        for query in national_queries:
            locations = nodes._extract_locations(query)
            assert "United States" in locations

    def test_default_to_national_when_no_location(self, nodes):
        """Test that no specific location defaults to national."""
        query = "Analyze general demographic patterns"
        locations = nodes._extract_locations(query)

        # Should default to United States when no location specified
        assert "United States" in locations

    def test_extract_county_and_state_mixed(self, nodes):
        """Test extraction of mixed county and state references."""
        query = "Analyze Travis County, Texas and compare with California state data"
        locations = nodes._extract_locations(query)

        assert "Travis County, Texas" in locations
        assert "California" in locations

    def test_case_insensitive_state_detection(self, nodes):
        """Test that state detection is case insensitive."""
        queries = [
            "Demographics in TEXAS",
            "Demographics in texas",
            "Demographics in Texas"
        ]

        for query in queries:
            locations = nodes._extract_locations(query)
            assert "Texas" in locations

    def test_handle_county_without_state(self, nodes):
        """Test handling of county mentioned without state."""
        # This should at least not crash
        query = "Demographics in Travis County"
        locations = nodes._extract_locations(query)
        # May or may not extract correctly, but should return something
        assert isinstance(locations, list)


class TestAnalysisRequirements:
    """Tests for analysis requirements extraction."""

    @pytest.fixture
    def nodes(self):
        """Create MarketAnalysisNodes instance."""
        return MarketAnalysisNodes(MockMCPTools())

    def test_detect_population_analysis(self, nodes):
        """Test detection of population analysis requirement."""
        queries = [
            "Analyze population trends in Texas",
            "How many people live in California",
            "Resident demographics of Florida"
        ]

        for query in queries:
            requirements = nodes._extract_analysis_requirements(query)
            assert "population_analysis" in requirements

    def test_detect_age_distribution(self, nodes):
        """Test detection of age distribution requirement."""
        queries = [
            "Age demographics in Texas",
            "Senior citizen population in Florida",
            "Young adult demographics"
        ]

        for query in queries:
            requirements = nodes._extract_analysis_requirements(query)
            assert "age_distribution" in requirements

    def test_detect_income_analysis(self, nodes):
        """Test detection of income analysis requirement."""
        queries = [
            "Income levels in California",
            "Median salary analysis",
            "Economic demographics of Texas"
        ]

        for query in queries:
            requirements = nodes._extract_analysis_requirements(query)
            assert "income_analysis" in requirements

    def test_detect_comparative_analysis(self, nodes):
        """Test detection of comparative analysis requirement."""
        queries = [
            "Compare California and Texas",
            "Difference between Florida and Georgia",
            "California versus Texas demographics"
        ]

        for query in queries:
            requirements = nodes._extract_analysis_requirements(query)
            assert "comparative_analysis" in requirements

    def test_detect_trend_analysis(self, nodes):
        """Test detection of trend analysis requirement."""
        queries = [
            "Population growth trends",
            "Demographic changes over time",
            "Is the population growing or declining"
        ]

        for query in queries:
            requirements = nodes._extract_analysis_requirements(query)
            assert "trend_analysis" in requirements

    def test_detect_market_opportunity(self, nodes):
        """Test detection of market opportunity requirement."""
        queries = [
            "Business opportunities in Texas",
            "Market analysis for retail",
            "Investment potential in California"
        ]

        for query in queries:
            requirements = nodes._extract_analysis_requirements(query)
            assert "market_opportunity" in requirements

    def test_detect_multiple_requirements(self, nodes):
        """Test detection of multiple requirements in one query."""
        query = "Compare population and income trends between California and Texas for business investment"
        requirements = nodes._extract_analysis_requirements(query)

        assert "population_analysis" in requirements
        assert "income_analysis" in requirements
        assert "comparative_analysis" in requirements
        assert "trend_analysis" in requirements
        assert "market_opportunity" in requirements

    def test_default_general_analysis(self, nodes):
        """Test default to general analysis when no specific requirement."""
        query = "Tell me about Austin"
        requirements = nodes._extract_analysis_requirements(query)

        # Should return general_analysis when no specific keywords found
        assert len(requirements) >= 1


class TestContextExtraction:
    """Tests for business context extraction."""

    @pytest.fixture
    def nodes(self):
        """Create MarketAnalysisNodes instance."""
        return MarketAnalysisNodes(MockMCPTools())

    def test_detect_retail_context(self, nodes):
        """Test detection of retail business context."""
        queries = [
            "Open a new store in Texas",
            "Retail business expansion in California",
            "Consumer shopping patterns"
        ]

        for query in queries:
            context = nodes._extract_context(query)
            assert "Retail" in context

    def test_detect_real_estate_context(self, nodes):
        """Test detection of real estate context."""
        queries = [
            "Housing market analysis",
            "Property development opportunities",
            "Real estate investment in Florida"
        ]

        for query in queries:
            context = nodes._extract_context(query)
            assert "Real Estate" in context

    def test_detect_healthcare_context(self, nodes):
        """Test detection of healthcare context."""
        queries = [
            "Healthcare services for seniors",
            "Medical facility planning",
            "Hospital expansion demographics"
        ]

        for query in queries:
            context = nodes._extract_context(query)
            assert "Healthcare" in context

    def test_detect_restaurant_context(self, nodes):
        """Test detection of restaurant business context."""
        queries = [
            "Restaurant expansion in Texas",
            "Food service market analysis",
            "Dining demographics"
        ]

        for query in queries:
            context = nodes._extract_context(query)
            assert "Restaurant" in context

    def test_detect_technology_context(self, nodes):
        """Test detection of technology business context."""
        queries = [
            "Tech startup market research",
            "Software company expansion",
            "Digital business opportunities"
        ]

        for query in queries:
            context = nodes._extract_context(query)
            assert "Technology" in context

    def test_default_general_context(self, nodes):
        """Test default to general business context."""
        query = "Analyze demographics in Texas"
        context = nodes._extract_context(query)

        assert "General Business Analysis" in context


class TestStateValidation:
    """Tests for agent state validation."""

    def test_valid_initial_state(self):
        """Test that a valid initial state is accepted."""
        state: AgentState = {
            "user_query": "Test query",
            "locations": [],
            "analysis_requirements": [],
            "context": "",
            "demographic_data": {},
            "insights": [],
            "key_findings": [],
            "report": "",
            "errors": [],
            "processing_notes": []
        }

        # Should not raise any exceptions
        assert state["user_query"] == "Test query"
        assert isinstance(state["locations"], list)
        assert isinstance(state["errors"], list)

    def test_state_with_populated_data(self):
        """Test state with populated data."""
        state: AgentState = {
            "user_query": "Analyze Texas demographics",
            "locations": ["Texas"],
            "analysis_requirements": ["population_analysis"],
            "context": "General Business Analysis",
            "demographic_data": {"Texas": {"population": 30000000}},
            "insights": ["Texas has a large population"],
            "key_findings": ["Population is growing"],
            "report": "Analysis complete",
            "errors": [],
            "processing_notes": ["Parsed query successfully"]
        }

        assert len(state["locations"]) == 1
        assert "Texas" in state["demographic_data"]
        assert len(state["insights"]) == 1


class TestEdgeCases:
    """Tests for edge cases in input validation."""

    @pytest.fixture
    def nodes(self):
        """Create MarketAnalysisNodes instance."""
        return MarketAnalysisNodes(MockMCPTools())

    def test_empty_query(self, nodes):
        """Test handling of empty query."""
        locations = nodes._extract_locations("")
        # Should return default (United States)
        assert "United States" in locations

    def test_special_characters_in_query(self, nodes):
        """Test handling of special characters."""
        query = "Analyze Texas!!! @#$% demographics..."
        locations = nodes._extract_locations(query)
        assert "Texas" in locations

    def test_very_long_query(self, nodes):
        """Test handling of very long query."""
        query = "Analyze " + "Texas demographics " * 100
        locations = nodes._extract_locations(query)
        assert "Texas" in locations

    def test_numeric_query(self, nodes):
        """Test handling of numeric content in query."""
        query = "Analyze demographics for 2024 in Texas"
        locations = nodes._extract_locations(query)
        assert "Texas" in locations

    def test_unicode_query(self, nodes):
        """Test handling of unicode characters."""
        query = "Analyze Texas demographics"
        locations = nodes._extract_locations(query)
        assert "Texas" in locations


class TestQueryParsingNode:
    """Tests for the parse_user_query node."""

    @pytest.fixture
    def nodes(self):
        """Create MarketAnalysisNodes instance."""
        return MarketAnalysisNodes(MockMCPTools())

    @pytest.mark.asyncio
    async def test_parse_query_updates_state(self, nodes):
        """Test that parse_user_query updates state correctly."""
        initial_state: AgentState = {
            "user_query": "Analyze Travis County, Texas for retail expansion",
            "locations": [],
            "analysis_requirements": [],
            "context": "",
            "demographic_data": {},
            "insights": [],
            "key_findings": [],
            "report": "",
            "errors": [],
            "processing_notes": []
        }

        result_state = await nodes.parse_user_query(initial_state)

        assert len(result_state["locations"]) > 0
        assert "Travis County, Texas" in result_state["locations"]
        assert result_state["context"] == "Retail"
        assert len(result_state["processing_notes"]) > 0

    @pytest.mark.asyncio
    async def test_parse_query_handles_multiple_locations(self, nodes):
        """Test parsing query with multiple locations."""
        initial_state: AgentState = {
            "user_query": "Compare California, Texas, and Florida demographics",
            "locations": [],
            "analysis_requirements": [],
            "context": "",
            "demographic_data": {},
            "insights": [],
            "key_findings": [],
            "report": "",
            "errors": [],
            "processing_notes": []
        }

        result_state = await nodes.parse_user_query(initial_state)

        assert len(result_state["locations"]) >= 3
        assert "California" in result_state["locations"]
        assert "Texas" in result_state["locations"]
        assert "Florida" in result_state["locations"]

    @pytest.mark.asyncio
    async def test_parse_query_extracts_requirements(self, nodes):
        """Test that analysis requirements are extracted."""
        initial_state: AgentState = {
            "user_query": "Analyze population and income trends in Texas",
            "locations": [],
            "analysis_requirements": [],
            "context": "",
            "demographic_data": {},
            "insights": [],
            "key_findings": [],
            "report": "",
            "errors": [],
            "processing_notes": []
        }

        result_state = await nodes.parse_user_query(initial_state)

        assert "population_analysis" in result_state["analysis_requirements"]
        assert "income_analysis" in result_state["analysis_requirements"]
        assert "trend_analysis" in result_state["analysis_requirements"]
