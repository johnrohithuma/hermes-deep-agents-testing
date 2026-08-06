from __future__ import annotations

import argparse
import os

from fastmcp import FastMCP

from unified_research.repository import ResearchRepository


def _active_customer() -> str:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--customer", default=os.getenv("ACTIVE_CUSTOMER", "customer_a"))
    args, _ = parser.parse_known_args()
    return args.customer


CUSTOMER_ID = _active_customer()
repository = ResearchRepository(CUSTOMER_ID)
mcp = FastMCP(f"QONIQ Research Tools - {CUSTOMER_ID}")


@mcp.tool()
def get_customer_specification() -> dict:
    """Return the specification for the customer assigned to this MCP server.

    The caller cannot choose another customer. Customer identity is fixed when the
    server process starts.
    """
    return repository.get_customer_specification()


@mcp.tool()
def list_available_documents() -> list[dict]:
    """List document summaries available to the active customer."""
    return repository.list_documents()


@mcp.tool()
def search_test_documents(query: str, max_results: int = 5) -> list[dict]:
    """Search the active customer's mock research documents.

    Use this tool to locate candidate evidence. Results include document IDs and
    abstracts, but not full text.
    """
    return repository.search_documents(query=query, max_results=max_results)


@mcp.tool()
def get_document(document_id: str) -> dict:
    """Retrieve the full text of one document available to the active customer."""
    return repository.get_document(document_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
