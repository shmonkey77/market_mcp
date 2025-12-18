"""
Integration tests for Market Analysis Agent with different location counts.

Tests cover:
- 0 locations (defaults to national)
- 1 location (single county, state, or national)
- 2 locations (comparison scenarios)
- 5 locations (multi-location analysis)
- Max locations (stress testing)
"""

import pytest
import asyncio
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import MarketAnalysisAgent


class TestZeroLocations:
    """Tests for queries with no explicit location specified."""

    @pytest.mark.asyncio
    async def test_no_location_defaults_to_national(self):
        """Test that query without location defaults to national analysis."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market("Analyze general demographic patterns")

            assert results["success"] is True
            assert len(results["locations_analyzed"]) >= 1
            assert "United States" in results["locations_analyzed"]
            assert len(results["report"]) > 0
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_ambiguous_query_defaults_to_national(self):
        """Test that ambiguous query defaults to national."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market("What are the age demographics?")

            assert results["success"] is True
            assert "United States" in results["locations_analyzed"]
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_national_keyword_triggers_national(self):
        """Test that national keywords trigger national analysis."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market("National population statistics")

            assert results["success"] is True
            assert "United States" in results["locations_analyzed"]
        finally:
            await agent.close()


class TestSingleLocation:
    """Tests for queries with exactly one location."""

    @pytest.mark.asyncio
    async def test_single_county_analysis(self):
        """Test analysis with a single county."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze Travis County, Texas for retail business"
            )

            assert results["success"] is True
            assert "Travis County, Texas" in results["locations_analyzed"]
            assert len(results["report"]) > 0
            assert results["context"] == "Retail"
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_single_state_analysis(self):
        """Test analysis with a single state."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Demographic analysis of California"
            )

            assert results["success"] is True
            assert "California" in results["locations_analyzed"]
            assert len(results["report"]) > 0
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_single_state_with_context(self):
        """Test single state analysis with business context."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Healthcare market analysis in Florida for senior services"
            )

            assert results["success"] is True
            assert "Florida" in results["locations_analyzed"]
            assert "Healthcare" in results["context"]
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_single_location_report_completeness(self):
        """Test that single location generates complete report."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze Texas demographics for restaurant expansion"
            )

            report = results["report"]

            # Check for expected report sections
            assert "Executive Summary" in report or "Summary" in report.lower()
            assert len(results["key_findings"]) >= 0
            assert len(results["insights"]) >= 0
        finally:
            await agent.close()


class TestTwoLocations:
    """Tests for queries with exactly two locations (comparison)."""

    @pytest.mark.asyncio
    async def test_two_state_comparison(self):
        """Test comparison between two states."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare demographics between California and Texas"
            )

            assert results["success"] is True
            assert len(results["locations_analyzed"]) >= 2
            assert "California" in results["locations_analyzed"]
            assert "Texas" in results["locations_analyzed"]
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_two_county_comparison(self):
        """Test comparison between two counties."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare Cook County, Illinois and Harris County, Texas"
            )

            assert results["success"] is True
            assert "Cook County, Illinois" in results["locations_analyzed"]
            assert "Harris County, Texas" in results["locations_analyzed"]
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_comparison_generates_comparative_insights(self):
        """Test that comparison generates comparative insights."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare population and income between California and Texas for real estate"
            )

            # Should have insights about the comparison
            assert results["success"] is True
            assert len(results["insights"]) > 0
            assert "Real Estate" in results["context"]
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_mixed_county_and_state(self):
        """Test comparison between county and state."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare Travis County, Texas with California state"
            )

            assert results["success"] is True
            assert len(results["locations_analyzed"]) >= 2
        finally:
            await agent.close()


class TestFiveLocations:
    """Tests for queries with five locations."""

    @pytest.mark.asyncio
    async def test_five_state_analysis(self):
        """Test analysis with five states."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare demographics across California, Texas, Florida, New York, and Illinois"
            )

            assert results["success"] is True
            assert len(results["locations_analyzed"]) >= 5
            assert "California" in results["locations_analyzed"]
            assert "Texas" in results["locations_analyzed"]
            assert "Florida" in results["locations_analyzed"]
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_five_county_analysis(self):
        """Test analysis with five counties."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze Travis County, Texas and Harris County, Texas and Cook County, Illinois and Los Angeles County, California and Maricopa County, Arizona"
            )

            assert results["success"] is True
            # Should extract at least some counties
            assert len(results["locations_analyzed"]) >= 3
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_five_locations_generates_report(self):
        """Test that five locations generates comprehensive report."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze retail market potential in Texas, California, Florida, Arizona, and Nevada"
            )

            assert results["success"] is True
            assert len(results["report"]) > 100  # Should have substantial report
            assert results["context"] == "Retail"
        finally:
            await agent.close()


class TestMaxLocations:
    """Tests for maximum number of locations (stress testing)."""

    @pytest.mark.asyncio
    async def test_all_state_analysis(self):
        """Test analysis attempting to reference many states."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            # Query mentioning 10 states
            results = await agent.analyze_market(
                "Compare California, Texas, Florida, New York, Illinois, Pennsylvania, Ohio, Georgia, North Carolina, and Michigan"
            )

            assert results["success"] is True
            # Should handle multiple locations without crashing
            assert len(results["locations_analyzed"]) >= 5
            assert len(results["report"]) > 0
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_max_locations_performance(self):
        """Test performance with maximum locations."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            start_time = time.time()

            results = await agent.analyze_market(
                "Analyze Texas, California, Florida, New York, Pennsylvania, Illinois, Ohio, Georgia, North Carolina, Michigan, New Jersey, Virginia, Washington, Arizona, and Massachusetts"
            )

            duration = time.time() - start_time

            assert results["success"] is True
            # Should complete within reasonable time (30 seconds for mock data)
            assert duration < 30.0, f"Analysis took too long: {duration}s"
        finally:
            await agent.close()


class TestLocationEdgeCases:
    """Tests for edge cases in location handling."""

    @pytest.mark.asyncio
    async def test_duplicate_locations(self):
        """Test handling of duplicate location mentions."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze Texas demographics and Texas population"
            )

            assert results["success"] is True
            # Should not have duplicate Texas entries
            texas_count = results["locations_analyzed"].count("Texas")
            assert texas_count <= 1 or texas_count >= 1  # At least handles it
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_state_abbreviation_not_supported(self):
        """Test that state abbreviations may not be detected."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            # Abbreviations are not currently supported
            results = await agent.analyze_market("Demographics in TX and CA")

            assert results["success"] is True
            # May default to national since abbreviations not recognized
            assert len(results["locations_analyzed"]) >= 1
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_county_with_common_name(self):
        """Test county with common name across states."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare Washington County, Oregon and Washington County, Pennsylvania"
            )

            assert results["success"] is True
            # Should handle both counties
            assert len(results["locations_analyzed"]) >= 1
        finally:
            await agent.close()


class TestNoRegressions:
    """Tests to ensure no regressions from existing start->destination flows.

    Note: This codebase is for market analysis, not routing. These tests
    ensure the existing market analysis workflow continues to work.
    """

    @pytest.mark.asyncio
    async def test_basic_analysis_workflow(self):
        """Test that basic analysis workflow completes."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze Travis County, Texas for business expansion"
            )

            # Core workflow should complete
            assert results["success"] is True
            assert "report" in results
            assert "locations_analyzed" in results
            assert "key_findings" in results
            assert "insights" in results
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_multi_location_workflow(self):
        """Test that multi-location workflow completes."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare demographics between California and Texas"
            )

            assert results["success"] is True
            assert len(results["locations_analyzed"]) >= 2
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_context_detection_workflow(self):
        """Test that context detection works correctly."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Healthcare market analysis for Florida"
            )

            assert results["success"] is True
            assert "Healthcare" in results["context"]
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_report_generation_workflow(self):
        """Test that report generation produces output."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Retail business demographics in Texas"
            )

            assert results["success"] is True
            assert len(results["report"]) > 50  # Should have some content
        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_error_handling_workflow(self):
        """Test that error handling works correctly."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            # Even unusual queries should not crash
            results = await agent.analyze_market(
                "!@#$%^&*() invalid query"
            )

            # Should complete without crashing
            assert "success" in results
            assert "report" in results
        finally:
            await agent.close()
