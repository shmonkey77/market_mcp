#!/usr/bin/env python3
"""
Client script to interact with the Market Analysis AI Agent API.
Usage: python agent_client.py "Your query here"
"""

import sys
import requests
import json
from typing import Optional

# API Configuration
API_BASE_URL = "http://localhost:8001"


def check_health() -> bool:
    """Check if the API server is healthy."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        response.raise_for_status()
        health_data = response.json()
        return health_data.get("agent_initialized", False)
    except Exception as e:
        print(f"❌ Error connecting to API server: {e}")
        print(f"Make sure the server is running at {API_BASE_URL}")
        return False


def get_workflow() -> Optional[str]:
    """Get the workflow diagram."""
    try:
        response = requests.get(f"{API_BASE_URL}/workflow", timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("diagram", "")
    except Exception as e:
        print(f"❌ Error fetching workflow: {e}")
        return None


def list_specialists() -> None:
    """List available specialists."""
    try:
        response = requests.get(f"{API_BASE_URL}/specialists", timeout=5)
        response.raise_for_status()
        data = response.json()

        print("\n🤖 Available Specialists:")
        print("=" * 60)
        for specialist_type, info in data["specialists"].items():
            print(f"\n{info['name']}:")
            print(f"  {info['description']}")
        print()
    except Exception as e:
        print(f"❌ Error fetching specialists: {e}")


def analyze_market(query: str) -> None:
    """Send analysis request to the API."""
    try:
        print(f"\n🔍 Analyzing: {query}")
        print("=" * 60)
        print("⏳ Processing... (this may take 10-30 seconds)")
        print()

        response = requests.post(
            f"{API_BASE_URL}/analyze",
            json={"query": query},
            timeout=120
        )

        response.raise_for_status()
        result = response.json()

        if result["success"]:
            print("✅ Analysis Completed Successfully!")
            print()

            if result.get("locations_analyzed"):
                print(f"📍 Locations: {', '.join(result['locations_analyzed'])}")

            if result.get("data_types"):
                print(f"📊 Data Types: {', '.join(result['data_types'])}")

            if result.get("specialists_used"):
                print(f"🤖 Specialists Used: {', '.join(result['specialists_used'])}")

            print()
            print("📋 Report:")
            print("-" * 60)
            print(result["report"])
            print("-" * 60)
        else:
            print(f"❌ Analysis Failed: {result.get('error', 'Unknown error')}")

    except requests.exceptions.Timeout:
        print("❌ Request timed out. The analysis might be taking longer than expected.")
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error: {e}")
        try:
            error_detail = e.response.json()
            print(f"Details: {error_detail.get('detail', 'No details available')}")
        except:
            pass
    except Exception as e:
        print(f"❌ Error: {e}")


def print_usage():
    """Print usage information."""
    print("""
Market Analysis AI Agent Client
================================

Usage:
    python agent_client.py "your query here"
    python agent_client.py --workflow
    python agent_client.py --specialists
    python agent_client.py --interactive

Examples:
    python agent_client.py "Get median income for Santa Clara County, California"
    python agent_client.py "Compare demographics of Austin and San Francisco"
    python agent_client.py "What is the population of Texas?"

Options:
    --workflow      Display the multi-agent workflow diagram
    --specialists   List all available specialist agents
    --interactive   Start interactive mode
    --help          Show this help message
    """)


def interactive_mode():
    """Run in interactive mode."""
    print("\n🤖 Market Analysis AI Agent - Interactive Mode")
    print("=" * 60)
    print("Type your queries or commands:")
    print("  - Enter a query to analyze")
    print("  - Type 'workflow' to see the workflow diagram")
    print("  - Type 'specialists' to list available specialists")
    print("  - Type 'quit' or 'exit' to quit")
    print()

    while True:
        try:
            query = input("\n📝 Query: ").strip()

            if not query:
                continue

            if query.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break

            if query.lower() == 'workflow':
                workflow = get_workflow()
                if workflow:
                    print(workflow)
                continue

            if query.lower() == 'specialists':
                list_specialists()
                continue

            # Otherwise treat as analysis query
            analyze_market(query)

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main entry point."""
    # Check if server is healthy
    if not check_health():
        print("\n💡 To start the server, run:")
        print("   python run_agent_server.py")
        sys.exit(1)

    # Parse command line arguments
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(0)

    arg = sys.argv[1]

    if arg in ['--help', '-h']:
        print_usage()
    elif arg == '--workflow':
        workflow = get_workflow()
        if workflow:
            print(workflow)
    elif arg == '--specialists':
        list_specialists()
    elif arg == '--interactive':
        interactive_mode()
    else:
        # Treat as query
        query = ' '.join(sys.argv[1:])
        analyze_market(query)


if __name__ == "__main__":
    main()
