"""
Pytest configuration and shared fixtures for Market Analysis Agent tests.
"""

import pytest
import asyncio
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import MarketAnalysisAgent, MockMCPTools, MarketAnalysisNodes


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_mcp_tools():
    """Provide mock MCP tools for testing."""
    return MockMCPTools()


@pytest.fixture
def market_analysis_nodes(mock_mcp_tools):
    """Provide MarketAnalysisNodes instance with mock tools."""
    return MarketAnalysisNodes(mock_mcp_tools)


@pytest.fixture
async def agent():
    """Provide a MarketAnalysisAgent instance with mock tools."""
    agent = MarketAnalysisAgent(use_mock_tools=True)
    yield agent
    await agent.close()


# Test data fixtures for county demographics
MOCK_COUNTY_DATA = {
    "Travis County, Texas": {
        "fips": "48453",
        "name": "Travis County, Texas",
        "geography_level": "county",
        "population": {
            "total": {"acs_5yr": 1290188, "acs_1yr": 1318814}
        },
        "age": {
            "under_18": {"acs_5yr": 245000, "acs_1yr": 250000},
            "18_to_64": {"acs_5yr": 900000, "acs_1yr": 920000},
            "65_and_over": {"acs_5yr": 145000, "acs_1yr": 148000}
        },
        "income": {
            "median_household": {"acs_5yr": 78000, "acs_1yr": 82000}
        }
    },
    "Harris County, Texas": {
        "fips": "48201",
        "name": "Harris County, Texas",
        "geography_level": "county",
        "population": {
            "total": {"acs_5yr": 4700000, "acs_1yr": 4800000}
        },
        "age": {
            "under_18": {"acs_5yr": 1200000, "acs_1yr": 1220000},
            "18_to_64": {"acs_5yr": 2900000, "acs_1yr": 2960000},
            "65_and_over": {"acs_5yr": 600000, "acs_1yr": 620000}
        },
        "income": {
            "median_household": {"acs_5yr": 62000, "acs_1yr": 65000}
        }
    },
    "Cook County, Illinois": {
        "fips": "17031",
        "name": "Cook County, Illinois",
        "geography_level": "county",
        "population": {
            "total": {"acs_5yr": 5200000, "acs_1yr": 5150000}
        },
        "age": {
            "under_18": {"acs_5yr": 1100000, "acs_1yr": 1080000},
            "18_to_64": {"acs_5yr": 3400000, "acs_1yr": 3350000},
            "65_and_over": {"acs_5yr": 700000, "acs_1yr": 720000}
        },
        "income": {
            "median_household": {"acs_5yr": 68000, "acs_1yr": 71000}
        }
    },
    "Los Angeles County, California": {
        "fips": "06037",
        "name": "Los Angeles County, California",
        "geography_level": "county",
        "population": {
            "total": {"acs_5yr": 10000000, "acs_1yr": 9900000}
        },
        "age": {
            "under_18": {"acs_5yr": 2200000, "acs_1yr": 2150000},
            "18_to_64": {"acs_5yr": 6500000, "acs_1yr": 6400000},
            "65_and_over": {"acs_5yr": 1300000, "acs_1yr": 1350000}
        },
        "income": {
            "median_household": {"acs_5yr": 72000, "acs_1yr": 75000}
        }
    },
    "Maricopa County, Arizona": {
        "fips": "04013",
        "name": "Maricopa County, Arizona",
        "geography_level": "county",
        "population": {
            "total": {"acs_5yr": 4400000, "acs_1yr": 4600000}
        },
        "age": {
            "under_18": {"acs_5yr": 1000000, "acs_1yr": 1050000},
            "18_to_64": {"acs_5yr": 2800000, "acs_1yr": 2920000},
            "65_and_over": {"acs_5yr": 600000, "acs_1yr": 630000}
        },
        "income": {
            "median_household": {"acs_5yr": 68000, "acs_1yr": 72000}
        }
    }
}

# Test data fixtures for state demographics
MOCK_STATE_DATA = {
    "Texas": {
        "fips": "48",
        "name": "Texas",
        "geography_level": "state",
        "population": {
            "total": {"acs_5yr": 30000000, "acs_1yr": 30500000}
        },
        "age": {
            "under_18": {"acs_5yr": 7500000, "acs_1yr": 7600000},
            "18_to_64": {"acs_5yr": 19000000, "acs_1yr": 19200000},
            "65_and_over": {"acs_5yr": 3500000, "acs_1yr": 3700000}
        },
        "income": {
            "median_household": {"acs_5yr": 65000, "acs_1yr": 68000}
        }
    },
    "California": {
        "fips": "06",
        "name": "California",
        "geography_level": "state",
        "population": {
            "total": {"acs_5yr": 39500000, "acs_1yr": 39100000}
        },
        "age": {
            "under_18": {"acs_5yr": 8800000, "acs_1yr": 8600000},
            "18_to_64": {"acs_5yr": 25500000, "acs_1yr": 25200000},
            "65_and_over": {"acs_5yr": 5200000, "acs_1yr": 5300000}
        },
        "income": {
            "median_household": {"acs_5yr": 80000, "acs_1yr": 83000}
        }
    },
    "Florida": {
        "fips": "12",
        "name": "Florida",
        "geography_level": "state",
        "population": {
            "total": {"acs_5yr": 22000000, "acs_1yr": 22500000}
        },
        "age": {
            "under_18": {"acs_5yr": 4300000, "acs_1yr": 4400000},
            "18_to_64": {"acs_5yr": 13200000, "acs_1yr": 13500000},
            "65_and_over": {"acs_5yr": 4500000, "acs_1yr": 4600000}
        },
        "income": {
            "median_household": {"acs_5yr": 59000, "acs_1yr": 62000}
        }
    },
    "Illinois": {
        "fips": "17",
        "name": "Illinois",
        "geography_level": "state",
        "population": {
            "total": {"acs_5yr": 12700000, "acs_1yr": 12600000}
        },
        "age": {
            "under_18": {"acs_5yr": 2800000, "acs_1yr": 2750000},
            "18_to_64": {"acs_5yr": 8000000, "acs_1yr": 7900000},
            "65_and_over": {"acs_5yr": 1900000, "acs_1yr": 1950000}
        },
        "income": {
            "median_household": {"acs_5yr": 69000, "acs_1yr": 72000}
        }
    },
    "Arizona": {
        "fips": "04",
        "name": "Arizona",
        "geography_level": "state",
        "population": {
            "total": {"acs_5yr": 7200000, "acs_1yr": 7400000}
        },
        "age": {
            "under_18": {"acs_5yr": 1600000, "acs_1yr": 1650000},
            "18_to_64": {"acs_5yr": 4500000, "acs_1yr": 4620000},
            "65_and_over": {"acs_5yr": 1100000, "acs_1yr": 1130000}
        },
        "income": {
            "median_household": {"acs_5yr": 62000, "acs_1yr": 65000}
        }
    }
}

# National demographics fixture
MOCK_NATIONAL_DATA = {
    "United States": {
        "fips": "US",
        "name": "United States",
        "geography_level": "national",
        "population": {
            "total": {"acs_5yr": 333000000, "acs_1yr": 335000000}
        },
        "age": {
            "under_18": {"acs_5yr": 73000000, "acs_1yr": 74000000},
            "18_to_64": {"acs_5yr": 206000000, "acs_1yr": 208000000},
            "65_and_over": {"acs_5yr": 54000000, "acs_1yr": 56000000}
        },
        "income": {
            "median_household": {"acs_5yr": 70000, "acs_1yr": 72000}
        }
    }
}


@pytest.fixture
def mock_county_data():
    """Provide mock county demographic data."""
    return MOCK_COUNTY_DATA.copy()


@pytest.fixture
def mock_state_data():
    """Provide mock state demographic data."""
    return MOCK_STATE_DATA.copy()


@pytest.fixture
def mock_national_data():
    """Provide mock national demographic data."""
    return MOCK_NATIONAL_DATA.copy()


# Golden snapshot fixtures for expected report outputs
GOLDEN_SNAPSHOTS = {
    "single_county_retail": {
        "query": "Analyze Travis County, Texas for retail business expansion",
        "expected_sections": [
            "Executive Summary",
            "Key Findings",
            "Detailed Analysis",
            "Business Recommendations",
            "Market Opportunities"
        ],
        "expected_context": "Retail",
        "expected_locations": ["Travis County, Texas"]
    },
    "multi_state_comparison": {
        "query": "Compare demographics between California and Texas for real estate investment",
        "expected_sections": [
            "Executive Summary",
            "Key Findings",
            "Detailed Analysis"
        ],
        "expected_context": "Real Estate",
        "expected_locations": ["California", "Texas"]
    },
    "national_healthcare": {
        "query": "National age demographics for healthcare services targeting seniors",
        "expected_sections": [
            "Executive Summary"
        ],
        "expected_context": "Healthcare",
        "expected_locations": ["United States"]
    }
}


@pytest.fixture
def golden_snapshots():
    """Provide golden snapshot test data."""
    return GOLDEN_SNAPSHOTS.copy()
