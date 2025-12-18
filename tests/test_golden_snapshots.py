"""
Golden snapshot tests for Market Analysis Agent.

Tests verify that report outputs match expected structure and content patterns.
These tests help ensure report quality and consistency across changes.
"""

import pytest
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import MarketAnalysisAgent


# Golden snapshot data directory
SNAPSHOT_DIR = os.path.join(os.path.dirname(__file__), "snapshots")


class TestGoldenSnapshots:
    """Tests that verify report outputs match expected patterns."""

    @pytest.fixture(autouse=True)
    def setup_snapshot_dir(self):
        """Ensure snapshot directory exists."""
        os.makedirs(SNAPSHOT_DIR, exist_ok=True)

    @pytest.mark.asyncio
    async def test_single_county_retail_snapshot(self, golden_snapshots):
        """Test single county retail analysis matches expected structure."""
        snapshot = golden_snapshots["single_county_retail"]
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(snapshot["query"])

            # Verify structure
            assert results["success"] is True

            # Verify locations
            for location in snapshot["expected_locations"]:
                assert location in results["locations_analyzed"]

            # Verify context
            assert snapshot["expected_context"] in results["context"]

            # Verify report sections exist
            report = results["report"]
            for section in snapshot["expected_sections"]:
                assert section in report, f"Missing section: {section}"

            # Save snapshot for reference
            self._save_snapshot("single_county_retail", results)

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_multi_state_comparison_snapshot(self, golden_snapshots):
        """Test multi-state comparison matches expected structure."""
        snapshot = golden_snapshots["multi_state_comparison"]
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(snapshot["query"])

            # Verify structure
            assert results["success"] is True

            # Verify locations
            for location in snapshot["expected_locations"]:
                assert location in results["locations_analyzed"]

            # Verify context
            assert snapshot["expected_context"] in results["context"]

            # Verify report sections exist
            report = results["report"]
            for section in snapshot["expected_sections"]:
                assert section in report, f"Missing section: {section}"

            # Save snapshot for reference
            self._save_snapshot("multi_state_comparison", results)

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_national_healthcare_snapshot(self, golden_snapshots):
        """Test national healthcare analysis matches expected structure."""
        snapshot = golden_snapshots["national_healthcare"]
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(snapshot["query"])

            # Verify structure
            assert results["success"] is True

            # Verify locations (should include United States)
            for location in snapshot["expected_locations"]:
                assert location in results["locations_analyzed"]

            # Verify context
            assert snapshot["expected_context"] in results["context"]

            # Verify report has content
            assert len(results["report"]) > 0

            # Save snapshot for reference
            self._save_snapshot("national_healthcare", results)

        finally:
            await agent.close()

    def _save_snapshot(self, name: str, results: dict):
        """Save snapshot to file for reference."""
        snapshot_path = os.path.join(SNAPSHOT_DIR, f"{name}.json")

        # Create sanitized snapshot (remove large data)
        snapshot_data = {
            "success": results["success"],
            "locations_analyzed": results["locations_analyzed"],
            "context": results["context"],
            "key_findings_count": len(results.get("key_findings", [])),
            "insights_count": len(results.get("insights", [])),
            "report_length": len(results.get("report", "")),
            "report_preview": results.get("report", "")[:500],
            "errors": results.get("errors", [])
        }

        with open(snapshot_path, "w") as f:
            json.dump(snapshot_data, f, indent=2)


class TestReportStructure:
    """Tests for report structure consistency."""

    @pytest.mark.asyncio
    async def test_report_has_executive_summary(self):
        """Test that reports include executive summary."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze Texas demographics for business"
            )

            assert "Executive Summary" in results["report"]

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_report_has_key_findings_section(self):
        """Test that reports with findings include key findings section."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Analyze Travis County, Texas demographics"
            )

            # If there are key findings, they should be in the report
            if results["key_findings"]:
                assert "Key Findings" in results["report"]

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_report_has_recommendations(self):
        """Test that business reports include recommendations."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Retail business opportunities in Texas"
            )

            # Should have recommendations for business queries
            assert "Recommendation" in results["report"] or "recommend" in results["report"].lower()

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_comparison_report_mentions_both_locations(self):
        """Test that comparison reports mention both locations."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Compare California and Texas demographics"
            )

            report = results["report"]

            # Report should reference both locations
            assert "California" in report or "california" in report.lower()
            assert "Texas" in report or "texas" in report.lower()

        finally:
            await agent.close()


class TestReportContent:
    """Tests for report content quality."""

    @pytest.mark.asyncio
    async def test_report_includes_population_data(self):
        """Test that reports include population information."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Population analysis of Texas"
            )

            # Report or insights should mention population
            has_population = (
                "population" in results["report"].lower() or
                any("population" in i.lower() for i in results["insights"])
            )
            assert has_population

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_report_includes_income_data_when_requested(self):
        """Test that reports include income data when requested."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            results = await agent.analyze_market(
                "Income demographics in California"
            )

            # Report or insights should mention income
            has_income = (
                "income" in results["report"].lower() or
                any("income" in i.lower() for i in results["insights"])
            )
            assert has_income

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_context_specific_recommendations(self):
        """Test that recommendations are context-specific."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        contexts = [
            ("retail", "Retail business in Texas"),
            ("healthcare", "Healthcare services in Florida"),
            ("real estate", "Real estate investment in California")
        ]

        for context_type, query in contexts:
            try:
                results = await agent.analyze_market(query)

                # Context should be detected
                assert context_type.replace("_", " ").lower() in results["context"].lower() or \
                       context_type.title() in results["context"]

            finally:
                await agent.close()
                agent = MarketAnalysisAgent(use_mock_tools=True)

        await agent.close()


class TestDataFixtures:
    """Tests using data fixtures."""

    @pytest.mark.asyncio
    async def test_county_data_fixture_values(self, mock_county_data):
        """Test that county data fixtures have expected structure."""
        for county_name, data in mock_county_data.items():
            assert "fips" in data
            assert "name" in data
            assert "geography_level" in data
            assert data["geography_level"] == "county"
            assert "population" in data
            assert "total" in data["population"]
            assert "age" in data
            assert "income" in data

    @pytest.mark.asyncio
    async def test_state_data_fixture_values(self, mock_state_data):
        """Test that state data fixtures have expected structure."""
        for state_name, data in mock_state_data.items():
            assert "fips" in data
            assert "name" in data
            assert "geography_level" in data
            assert data["geography_level"] == "state"
            assert "population" in data
            assert "total" in data["population"]

    @pytest.mark.asyncio
    async def test_national_data_fixture_values(self, mock_national_data):
        """Test that national data fixtures have expected structure."""
        us_data = mock_national_data["United States"]

        assert us_data["fips"] == "US"
        assert us_data["geography_level"] == "national"
        assert "population" in us_data
        assert us_data["population"]["total"]["acs_1yr"] > 300000000


class TestSnapshotConsistency:
    """Tests for snapshot consistency across runs."""

    @pytest.mark.asyncio
    async def test_deterministic_location_parsing(self):
        """Test that location parsing is deterministic."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            query = "Analyze Travis County, Texas and California"

            results1 = await agent.analyze_market(query)
            results2 = await agent.analyze_market(query)

            # Same query should produce same locations
            assert set(results1["locations_analyzed"]) == set(results2["locations_analyzed"])

        finally:
            await agent.close()

    @pytest.mark.asyncio
    async def test_deterministic_context_detection(self):
        """Test that context detection is deterministic."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            query = "Retail business analysis for Texas"

            results1 = await agent.analyze_market(query)
            results2 = await agent.analyze_market(query)

            # Same query should produce same context
            assert results1["context"] == results2["context"]

        finally:
            await agent.close()
