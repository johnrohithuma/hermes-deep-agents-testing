from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from langchain_mcp_adapters.client import MultiServerMCPClient
from rich import print


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def parse_args() -> argparse.Namespace:
    """Read the customer name supplied in the terminal command."""

    parser = argparse.ArgumentParser(
        description="Test the customer-specific MCP server without an LLM call."
    )

    parser.add_argument(
        "--customer",
        choices=["customer_a", "customer_b"],
        default="customer_a",
        help="Synthetic customer whose MCP server should be tested.",
    )

    return parser.parse_args()


def decode_tool_result(value: Any) -> Any:
    """Convert MCP text blocks into ordinary Python data.

    MCP tools may return content in this form:

    [
        {
            "type": "text",
            "text": "{\"customer_id\": \"customer_a\"}"
        }
    ]

    This function extracts the text and converts valid JSON into
    Python dictionaries or lists.
    """

    if isinstance(value, list):
        text_blocks: list[str] = []

        for block in value:
            if isinstance(block, dict) and block.get("type") == "text":
                text_blocks.append(str(block.get("text", "")))

        if text_blocks:
            combined_text = "\n".join(text_blocks)

            try:
                return json.loads(combined_text)
            except json.JSONDecodeError:
                return combined_text

    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value

    return value


def build_search_query(specification: dict[str, Any]) -> str:
    """Build a search query from the customer specification."""

    search_terms: list[str] = []

    product = specification.get("product", {})

    product_name = product.get("name")
    if product_name:
        search_terms.append(str(product_name))

    for synonym in product.get("synonyms", []):
        search_terms.append(str(synonym))

    for disease in specification.get("associated_diseases", []):
        search_terms.append(str(disease))

    for competitor in specification.get("competing_drugs", []):
        competitor_name = competitor.get("name")

        if competitor_name:
            search_terms.append(str(competitor_name))

        for synonym in competitor.get("synonyms", []):
            search_terms.append(str(synonym))

    return " ".join(search_terms)


def access_was_blocked(value: Any) -> bool:
    """Return True when the MCP result represents an access denial."""

    if isinstance(value, str):
        result_text = value
    else:
        try:
            result_text = json.dumps(value)
        except TypeError:
            result_text = str(value)

    blocked_messages = (
        "not available to customer",
        "Error calling tool",
        "RepositoryError",
        "access denied",
        "permission denied",
    )

    lowered_text = result_text.lower()

    return any(message.lower() in lowered_text for message in blocked_messages)


async def main() -> None:
    """Run the complete MCP smoke test."""

    args = parse_args()

    print(
        f"\n[bold cyan]Starting MCP smoke test for "
        f"{args.customer}[/bold cyan]\n"
    )

    client = MultiServerMCPClient(
        {
            "customer_research": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [
                    "-m",
                    "unified_research.mcp_server",
                    "--customer",
                    args.customer,
                ],
            }
        }
    )

    # Load all tools exposed by the customer-specific MCP server.
    loaded_tools = await client.get_tools()
    tools = {tool.name: tool for tool in loaded_tools}

    print("[bold]Loaded tools[/bold]")

    for tool_name in tools:
        print(f"  • {tool_name}")

    required_tools = {
        "get_customer_specification",
        "list_available_documents",
        "search_test_documents",
        "get_document",
    }

    missing_tools = required_tools.difference(tools)

    if missing_tools:
        missing = ", ".join(sorted(missing_tools))
        raise RuntimeError(f"Required MCP tools are missing: {missing}")

    # ---------------------------------------------------------
    # 1. Load the customer specification
    # ---------------------------------------------------------

    raw_specification = await tools[
        "get_customer_specification"
    ].ainvoke({})

    specification = decode_tool_result(raw_specification)

    if not isinstance(specification, dict):
        raise TypeError(
            "Customer specification was not returned as a dictionary. "
            f"Received: {type(specification).__name__}"
        )

    print("\n[bold green]Customer specification[/bold green]")
    print(specification)

    product = specification.get("product", {})
    product_name = product.get("name", "Unknown product")
    product_synonyms = product.get("synonyms", [])
    diseases = specification.get("associated_diseases", [])
    competitors = specification.get("competing_drugs", [])

    print("\n[bold]Product Research mapping[/bold]")
    print(f"Customer: {specification.get('display_name')}")
    print(f"Product: {product_name}")
    print(f"Product synonyms: {', '.join(product_synonyms)}")
    print(f"Diseases: {', '.join(diseases)}")

    print("Competing drugs:")

    for competitor in competitors:
        competitor_name = competitor.get("name", "Unknown competitor")
        synonyms = competitor.get("synonyms", [])
        synonyms_text = ", ".join(synonyms)

        print(f"  • {competitor_name} — synonyms: {synonyms_text}")

    # ---------------------------------------------------------
    # 2. List all documents available to this customer
    # ---------------------------------------------------------

    raw_documents = await tools[
        "list_available_documents"
    ].ainvoke({})

    available_documents = decode_tool_result(raw_documents)

    print("\n[bold green]Available documents[/bold green]")
    print(available_documents)

    # ---------------------------------------------------------
    # 3. Search using the product, disease, and competitors
    # ---------------------------------------------------------

    search_query = build_search_query(specification)

    print("\n[bold]Generated search query[/bold]")
    print(search_query)

    raw_search_results = await tools[
        "search_test_documents"
    ].ainvoke(
        {
            "query": search_query,
            "max_results": 10,
        }
    )

    search_results = decode_tool_result(raw_search_results)

    print("\n[bold green]Search results[/bold green]")
    print(search_results)

    if not isinstance(search_results, list):
        raise TypeError(
            "Search results were not returned as a list. "
            f"Received: {type(search_results).__name__}"
        )

    if not search_results:
        raise RuntimeError("No documents were returned by the search tool.")

    # ---------------------------------------------------------
    # 4. Retrieve the first complete document
    # ---------------------------------------------------------

    first_result = search_results[0]

    if not isinstance(first_result, dict):
        raise TypeError(
            "The first search result was not a dictionary. "
            f"Received: {type(first_result).__name__}"
        )

    first_document_id = first_result.get("document_id")

    if not first_document_id:
        raise KeyError(
            "The first search result does not contain a document_id."
        )

    raw_document = await tools["get_document"].ainvoke(
        {
            "document_id": first_document_id,
        }
    )

    full_document = decode_tool_result(raw_document)

    print("\n[bold green]First full document[/bold green]")
    print(full_document)

    # ---------------------------------------------------------
    # 5. Verify cross-customer access is blocked
    # ---------------------------------------------------------

    forbidden_document_id = (
        "BETA-001"
        if args.customer == "customer_a"
        else "ALPHA-001"
    )

    print(
        "\n[bold yellow]Customer-isolation test[/bold yellow]"
    )
    print(
        f"Attempting to retrieve forbidden document: "
        f"{forbidden_document_id}"
    )

    try:
        raw_forbidden_result = await tools["get_document"].ainvoke(
            {
                "document_id": forbidden_document_id,
            }
        )

        forbidden_result = decode_tool_result(
            raw_forbidden_result
        )

        if access_was_blocked(forbidden_result):
            print(
                "[bold green]Access correctly blocked.[/bold green]"
            )
            print(forbidden_result)
        else:
            print(
                "[bold red]ERROR: Cross-customer access was "
                "unexpectedly allowed.[/bold red]"
            )
            print(forbidden_result)
            raise RuntimeError(
                "Customer-isolation test failed."
            )

    except Exception as exc:
        # Some MCP versions raise an exception for tool errors instead
        # of returning the error as text. That is also a successful
        # isolation result.
        if access_was_blocked(str(exc)):
            print(
                "[bold green]Access correctly blocked.[/bold green]"
            )
            print(str(exc))
        else:
            raise

    print(
        "\n[bold green]MCP smoke test completed "
        "successfully.[/bold green]"
    )


if __name__ == "__main__":
    asyncio.run(main())