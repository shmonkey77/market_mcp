"""
Performance tests for Market Analysis Agent.

Tests validate latency targets by location count and ensure SLAs are met.

P50/P95 Latency Targets (with mock data):
- Single location: P50 < 500ms, P95 < 1000ms
- Two locations: P50 < 750ms, P95 < 1500ms
- Five locations: P50 < 1500ms, P95 < 3000ms
- Max locations (10+): P50 < 3000ms, P95 < 6000ms

Note: These targets are for mock data. Real API calls would have higher latency.
"""

import pytest
import asyncio
import time
import statistics
import sys
import os
from typing import List, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import MarketAnalysisAgent


# Performance SLA targets (in milliseconds)
LATENCY_TARGETS = {
    "single_location": {"p50": 500, "p95": 1000},
    "two_locations": {"p50": 750, "p95": 1500},
    "five_locations": {"p50": 1500, "p95": 3000},
    "max_locations": {"p50": 3000, "p95": 6000}
}

# Number of iterations for statistical significance
PERFORMANCE_ITERATIONS = 5


def calculate_percentiles(latencies: List[float]) -> Tuple[float, float]:
    """Calculate P50 and P95 percentiles from latency list."""
    if not latencies:
        return 0.0, 0.0

    sorted_latencies = sorted(latencies)
    n = len(sorted_latencies)

    p50_idx = int(n * 0.50)
    p95_idx = int(n * 0.95)

    p50 = sorted_latencies[min(p50_idx, n - 1)]
    p95 = sorted_latencies[min(p95_idx, n - 1)]

    return p50, p95


class TestSingleLocationPerformance:
    """Performance tests for single location queries."""

    @pytest.mark.asyncio
    async def test_single_state_latency(self):
        """Test latency for single state analysis."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market("Demographics of Texas")
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)

        print(f"\nSingle State Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")
        print(f"Target - P50: {LATENCY_TARGETS['single_location']['p50']}ms, P95: {LATENCY_TARGETS['single_location']['p95']}ms")

        assert p50 < LATENCY_TARGETS["single_location"]["p50"], \
            f"P50 latency {p50:.2f}ms exceeds target {LATENCY_TARGETS['single_location']['p50']}ms"
        assert p95 < LATENCY_TARGETS["single_location"]["p95"], \
            f"P95 latency {p95:.2f}ms exceeds target {LATENCY_TARGETS['single_location']['p95']}ms"

    @pytest.mark.asyncio
    async def test_single_county_latency(self):
        """Test latency for single county analysis."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "Analyze Travis County, Texas"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)

        print(f"\nSingle County Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")

        assert p50 < LATENCY_TARGETS["single_location"]["p50"]
        assert p95 < LATENCY_TARGETS["single_location"]["p95"]


class TestTwoLocationPerformance:
    """Performance tests for two location comparison queries."""

    @pytest.mark.asyncio
    async def test_two_state_comparison_latency(self):
        """Test latency for two state comparison."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "Compare California and Texas demographics"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)

        print(f"\nTwo State Comparison Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")
        print(f"Target - P50: {LATENCY_TARGETS['two_locations']['p50']}ms, P95: {LATENCY_TARGETS['two_locations']['p95']}ms")

        assert p50 < LATENCY_TARGETS["two_locations"]["p50"], \
            f"P50 latency {p50:.2f}ms exceeds target {LATENCY_TARGETS['two_locations']['p50']}ms"
        assert p95 < LATENCY_TARGETS["two_locations"]["p95"], \
            f"P95 latency {p95:.2f}ms exceeds target {LATENCY_TARGETS['two_locations']['p95']}ms"

    @pytest.mark.asyncio
    async def test_two_county_comparison_latency(self):
        """Test latency for two county comparison."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "Compare Cook County, Illinois and Harris County, Texas"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)

        print(f"\nTwo County Comparison Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")

        assert p50 < LATENCY_TARGETS["two_locations"]["p50"]
        assert p95 < LATENCY_TARGETS["two_locations"]["p95"]


class TestFiveLocationPerformance:
    """Performance tests for five location queries."""

    @pytest.mark.asyncio
    async def test_five_state_latency(self):
        """Test latency for five state analysis."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "Compare California, Texas, Florida, New York, and Illinois demographics"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)

        print(f"\nFive State Analysis Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")
        print(f"Target - P50: {LATENCY_TARGETS['five_locations']['p50']}ms, P95: {LATENCY_TARGETS['five_locations']['p95']}ms")

        assert p50 < LATENCY_TARGETS["five_locations"]["p50"], \
            f"P50 latency {p50:.2f}ms exceeds target {LATENCY_TARGETS['five_locations']['p50']}ms"
        assert p95 < LATENCY_TARGETS["five_locations"]["p95"], \
            f"P95 latency {p95:.2f}ms exceeds target {LATENCY_TARGETS['five_locations']['p95']}ms"


class TestMaxLocationPerformance:
    """Performance tests for maximum location queries."""

    @pytest.mark.asyncio
    async def test_ten_state_latency(self):
        """Test latency for ten state analysis."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "Compare California, Texas, Florida, New York, Illinois, Pennsylvania, Ohio, Georgia, North Carolina, and Michigan"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)

        print(f"\nTen State Analysis Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")
        print(f"Target - P50: {LATENCY_TARGETS['max_locations']['p50']}ms, P95: {LATENCY_TARGETS['max_locations']['p95']}ms")

        assert p50 < LATENCY_TARGETS["max_locations"]["p50"], \
            f"P50 latency {p50:.2f}ms exceeds target {LATENCY_TARGETS['max_locations']['p50']}ms"
        assert p95 < LATENCY_TARGETS["max_locations"]["p95"], \
            f"P95 latency {p95:.2f}ms exceeds target {LATENCY_TARGETS['max_locations']['p95']}ms"


class TestRegionalPerformance:
    """Performance tests for representative regions."""

    @pytest.mark.asyncio
    async def test_west_coast_region_latency(self):
        """Test latency for West Coast region analysis."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "Analyze demographics in California, Oregon, and Washington"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)
        print(f"\nWest Coast Region Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")

        # Should meet five location targets
        assert p50 < LATENCY_TARGETS["five_locations"]["p50"]

    @pytest.mark.asyncio
    async def test_texas_triangle_region_latency(self):
        """Test latency for Texas major metros analysis."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "Analyze Harris County, Texas and Travis County, Texas and Dallas County, Texas"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)
        print(f"\nTexas Triangle Region Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")

        # Should meet five location targets
        assert p50 < LATENCY_TARGETS["five_locations"]["p50"]

    @pytest.mark.asyncio
    async def test_national_analysis_latency(self):
        """Test latency for national-level analysis."""
        latencies = []

        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)

            try:
                start_time = time.perf_counter()
                results = await agent.analyze_market(
                    "National demographic trends for healthcare"
                )
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)

                assert results["success"] is True
            finally:
                await agent.close()

        p50, p95 = calculate_percentiles(latencies)
        print(f"\nNational Analysis Latency - P50: {p50:.2f}ms, P95: {p95:.2f}ms")

        # Should meet single location targets
        assert p50 < LATENCY_TARGETS["single_location"]["p50"]


class TestThroughput:
    """Tests for system throughput."""

    @pytest.mark.asyncio
    async def test_sequential_queries_throughput(self):
        """Test throughput for sequential queries."""
        queries = [
            "Demographics of Texas",
            "Demographics of California",
            "Demographics of Florida",
            "Demographics of New York",
            "Demographics of Illinois"
        ]

        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            start_time = time.perf_counter()

            for query in queries:
                results = await agent.analyze_market(query)
                assert results["success"] is True

            end_time = time.perf_counter()

            total_time = end_time - start_time
            queries_per_second = len(queries) / total_time

            print(f"\nSequential Throughput: {queries_per_second:.2f} queries/second")
            print(f"Total time for {len(queries)} queries: {total_time:.2f}s")

            # Should process at least 1 query per second
            assert queries_per_second >= 1.0, \
                f"Throughput {queries_per_second:.2f} q/s below minimum 1.0 q/s"

        finally:
            await agent.close()


class TestMemoryPerformance:
    """Tests for memory usage patterns."""

    @pytest.mark.asyncio
    async def test_agent_cleanup(self):
        """Test that agent cleanup works correctly."""
        # Create and close multiple agents
        for _ in range(10):
            agent = MarketAnalysisAgent(use_mock_tools=True)
            results = await agent.analyze_market("Demographics of Texas")
            assert results["success"] is True
            await agent.close()

        # If we get here without memory errors, cleanup is working
        assert True

    @pytest.mark.asyncio
    async def test_repeated_queries_stability(self):
        """Test stability under repeated queries."""
        agent = MarketAnalysisAgent(use_mock_tools=True)

        try:
            latencies = []

            for i in range(20):
                start_time = time.perf_counter()
                results = await agent.analyze_market(f"Demographics of state {i % 5}")
                end_time = time.perf_counter()

                latencies.append((end_time - start_time) * 1000)
                assert results["success"] is True

            # Check for latency degradation
            first_half_avg = statistics.mean(latencies[:10])
            second_half_avg = statistics.mean(latencies[10:])

            print(f"\nFirst 10 queries avg: {first_half_avg:.2f}ms")
            print(f"Last 10 queries avg: {second_half_avg:.2f}ms")

            # Second half should not be more than 2x slower (indicating memory leak)
            assert second_half_avg < first_half_avg * 2, \
                "Potential performance degradation detected"

        finally:
            await agent.close()


class TestPerformanceBenchmark:
    """Comprehensive performance benchmark."""

    @pytest.mark.asyncio
    async def test_full_benchmark(self):
        """Run full performance benchmark and report results."""
        benchmark_results = {}

        # Single location benchmark
        latencies = []
        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)
            try:
                start = time.perf_counter()
                await agent.analyze_market("Demographics of Texas")
                latencies.append((time.perf_counter() - start) * 1000)
            finally:
                await agent.close()
        benchmark_results["single_location"] = {
            "p50": calculate_percentiles(latencies)[0],
            "p95": calculate_percentiles(latencies)[1],
            "mean": statistics.mean(latencies),
            "stdev": statistics.stdev(latencies) if len(latencies) > 1 else 0
        }

        # Two location benchmark
        latencies = []
        for _ in range(PERFORMANCE_ITERATIONS):
            agent = MarketAnalysisAgent(use_mock_tools=True)
            try:
                start = time.perf_counter()
                await agent.analyze_market("Compare California and Texas")
                latencies.append((time.perf_counter() - start) * 1000)
            finally:
                await agent.close()
        benchmark_results["two_locations"] = {
            "p50": calculate_percentiles(latencies)[0],
            "p95": calculate_percentiles(latencies)[1],
            "mean": statistics.mean(latencies),
            "stdev": statistics.stdev(latencies) if len(latencies) > 1 else 0
        }

        # Print benchmark report
        print("\n" + "=" * 60)
        print("PERFORMANCE BENCHMARK REPORT")
        print("=" * 60)

        for scenario, metrics in benchmark_results.items():
            target = LATENCY_TARGETS.get(scenario, {})
            p50_status = "PASS" if metrics["p50"] < target.get("p50", float("inf")) else "FAIL"
            p95_status = "PASS" if metrics["p95"] < target.get("p95", float("inf")) else "FAIL"

            print(f"\n{scenario.upper().replace('_', ' ')}:")
            print(f"  P50: {metrics['p50']:.2f}ms [{p50_status}] (target: {target.get('p50', 'N/A')}ms)")
            print(f"  P95: {metrics['p95']:.2f}ms [{p95_status}] (target: {target.get('p95', 'N/A')}ms)")
            print(f"  Mean: {metrics['mean']:.2f}ms")
            print(f"  Stdev: {metrics['stdev']:.2f}ms")

        print("\n" + "=" * 60)
