import argparse
import json
import sys
from pathlib import Path

# Allow running directly as `python app/mcp/server.py` or `python -m app.mcp.server`
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from mcp.server.mcpserver import MCPServer

from app.core.database import SessionLocal
from app.modules.chat.tools import (
    _tool_get_donation_summary,
    _tool_get_expiring_donations,
    _tool_list_donations,
    _tool_list_food_requests,
    _tool_search_knowledge_base,
)
from app.modules.knowledge.service import KnowledgeService

mcp = MCPServer(
    name="SecondServe",
    instructions=(
        "MCP server exposing live SecondServe food donation inventory, expiry alerts, "
        "community food requests, and semantic SOP/guideline search."
    ),
)


@mcp.tool()
async def list_donations(
    category: str | None = None,
    status: str | None = None,
    location: str | None = None,
    search: str | None = None,
) -> dict:
    """List food donations filtered by category, status, location, or food name."""
    async with SessionLocal() as session:
        return await _tool_list_donations(
            {
                "category": category,
                "status": status,
                "location": location,
                "search": search,
            },
            session,
            None,
        )


@mcp.tool()
async def get_expiring_donations(within_days: int = 3) -> dict:
    """List active (pending or approved) donations expiring within the given number of days."""
    async with SessionLocal() as session:
        return await _tool_get_expiring_donations({"within_days": within_days}, session, None)


@mcp.tool()
async def get_donation_summary() -> dict:
    """Return total donation counts by status and urgent expiring count."""
    async with SessionLocal() as session:
        return await _tool_get_donation_summary({}, session, None)


@mcp.tool()
async def list_food_requests(
    urgency: str | None = None,
    status: str | None = None,
    location: str | None = None,
) -> dict:
    """List community food requests filtered by urgency, status, or location."""
    async with SessionLocal() as session:
        return await _tool_list_food_requests(
            {"urgency": urgency, "status": status, "location": location},
            session,
            None,
        )


@mcp.tool()
async def search_knowledge(query: str, limit: int = 4) -> dict:
    """Search SecondServe food safety guidelines and SOPs stored in pgvector."""
    async with SessionLocal() as session:
        return await _tool_search_knowledge_base({"query": query, "limit": limit}, session, None)


@mcp.resource("secondserve://summary", mime_type="application/json")
async def summary_resource() -> str:
    """Live JSON snapshot of SecondServe donations and food requests."""
    async with SessionLocal() as session:
        donations = await _tool_get_donation_summary({}, session, None)
        requests = await _tool_list_food_requests({}, session, None)
        return json.dumps(
            {
                "donations_summary": donations,
                "food_requests_count": requests.get("count", 0),
                "food_requests": requests.get("food_requests", []),
            },
            indent=2,
            default=str,
        )


@mcp.resource("secondserve://knowledge-sources", mime_type="application/json")
async def knowledge_sources_resource() -> str:
    """List of ingested SecondServe knowledge base documents."""
    async with SessionLocal() as session:
        try:
            service = KnowledgeService(session)
            sources = await service.list_sources()
            return json.dumps([s.model_dump() for s in sources], indent=2)
        except Exception as exc:
            return json.dumps({"sources": [], "note": str(exc)}, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the SecondServe MCP server.")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio",
        help="MCP transport protocol (default: stdio)",
    )
    args = parser.parse_args()
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
