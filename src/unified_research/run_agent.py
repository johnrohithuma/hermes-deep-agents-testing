from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from pydantic import BaseModel, Field
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from unified_research.model import build_model

PROJECT_ROOT = Path(__file__).resolve().parents[2]
console = Console()


class ResearchFindings(BaseModel):
    """Structured result returned by the evidence research subagent."""

    summary: str = Field(description="Concise synthesis of the evidence")
    supporting_document_ids: list[str] = Field(
        description="Document IDs that directly support the synthesis"
    )
    contradictions_or_gaps: list[str] = Field(
        description="Conflicts, limitations, or missing evidence"
    )
    confidence: float = Field(ge=0, le=1, description="Confidence from 0 to 1")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the local Deep Agents research POC")
    parser.add_argument(
        "--customer",
        choices=["customer_a", "customer_b"],
        default="customer_a",
        help="Mock customer whose isolated MCP server will be launched.",
    )
    parser.add_argument(
        "--query",
        default=(
            "Prepare a simple Product Research Report for the active customer. Load the product, "
            "associated disease, product synonyms, and competing drugs from the specification. "
            "Research the product and every competitor, distinguish direct evidence from indirect "
            "comparison, and write the final report to /workspace/final_report.md."
        ),
    )
    return parser.parse_args()


def prepare_run_directory(customer_id: str) -> tuple[str, Path]:
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    run_dir = PROJECT_ROOT / "runs" / customer_id / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    shutil.copytree(PROJECT_ROOT / "skills", run_dir / "skills")
    (run_dir / "workspace").mkdir()
    return run_id, run_dir


def message_text(message: BaseMessage) -> str:
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        texts: list[str] = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                texts.append(str(block.get("text", "")))
            elif isinstance(block, str):
                texts.append(block)
        return "\n".join(texts)
    return str(content)


def extract_final_text(result: dict[str, Any]) -> str:
    messages = result.get("messages", [])
    for message in reversed(messages):
        if isinstance(message, AIMessage):
            text = message_text(message).strip()
            if text:
                return text
    return "No final assistant message was returned."


def print_trace(messages: list[BaseMessage]) -> None:
    table = Table(title="Observed agent trace", show_lines=True)
    table.add_column("Step", justify="right")
    table.add_column("Type")
    table.add_column("Details")

    step = 0
    for message in messages:
        if isinstance(message, AIMessage) and getattr(message, "tool_calls", None):
            for tool_call in message.tool_calls:
                step += 1
                table.add_row(step.__str__(), "Tool request", str(tool_call.get("name")))
        elif isinstance(message, ToolMessage):
            step += 1
            preview = message_text(message).replace("\n", " ")[:180]
            table.add_row(step.__str__(), f"Tool result: {message.name}", preview)
    if step:
        console.print(table)
    else:
        console.print("[yellow]No tool calls were observed in the returned message history.[/yellow]")


async def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    args = parse_args()
    run_id, run_dir = prepare_run_directory(args.customer)

    console.print(
        Panel.fit(
            f"Customer: [bold]{args.customer}[/bold]\nRun: {run_id}\nWorkspace: {run_dir}",
            title="Deep Agents local experiment",
        )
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
    tools = await client.get_tools()
    console.print("Loaded MCP tools:", ", ".join(tool.name for tool in tools))

    model = build_model()
    evidence_subagent = {
        "name": "evidence-researcher",
        "description": (
            "Searches the active customer's documents, reads the best candidates, and returns "
            "structured evidence with contradictions and gaps."
        ),
        "system_prompt": (
            "You are a careful healthcare evidence researcher working only with mock data. "
            "First load the customer specification. Search the product and every competing drug using "
            "their names and synonyms. Inspect the full text of the strongest documents, cite "
            "document IDs, distinguish direct from indirect comparison, and report conflicts. "
            "Never claim access to documents that the tools did not return."
        ),
        "tools": tools,
        "model": model,
        "response_format": ResearchFindings,
    }

    agent = create_deep_agent(
        model=model,
        tools=tools,
        subagents=[evidence_subagent],
        system_prompt=(
            "You coordinate a customer-specific research workflow. Always begin by calling "
            "get_customer_specification. Create a plan before researching. Delegate detailed "
            "evidence review to the evidence-researcher subagent. Research the product, its associated "
            "disease, and all specified competing drugs. Use only documents exposed by the active "
            "MCP server. Distinguish direct evidence, indirect evidence, and inference. Follow the product-research "
            "skill. Write the final report to /workspace/final_report.md and also return it in your "
            "final response. This is a mock-data experiment, not medical advice."
        ),
        backend=FilesystemBackend(root_dir=str(run_dir), virtual_mode=True),
        skills=["/skills/"],
    )

    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": args.query}]},
        config={"configurable": {"thread_id": run_id}, "recursion_limit": 80},
    )

    final_text = extract_final_text(result)
    final_path = run_dir / "final_response.md"
    final_path.write_text(final_text, encoding="utf-8")
    metadata = {
        "run_id": run_id,
        "customer_id": args.customer,
        "query": args.query,
        "model": model.model_name,
        "mcp_tools": [tool.name for tool in tools],
        "created_at": datetime.now(UTC).isoformat(),
    }
    (run_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )

    print_trace(result.get("messages", []))
    console.print(Panel(final_text, title="Final response"))
    console.print(f"Saved run artifacts to [bold]{run_dir}[/bold]")


if __name__ == "__main__":
    asyncio.run(main())
