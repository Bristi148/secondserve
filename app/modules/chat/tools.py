from datetime import date, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.modules.auth.models import User
from app.modules.donations.models import Donation
from app.modules.donations.schemas import DonationCreate, DonationUpdate
from app.modules.donations.service import DonationService
from app.modules.knowledge.service import KnowledgeService
from app.modules.requests.models import FoodRequest

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "list_donations",
            "description": "List food donations from the database with optional filters by category, status, location, or food name search.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Filter by category, e.g. Grains, Vegetables, Cooked Food, Dairy, Bakery, Snacks."},
                    "status": {"type": "string", "enum": ["pending", "approved", "rejected", "cancelled"], "description": "Filter by donation status."},
                    "location": {"type": "string", "description": "Partial location match, e.g. Mirpur, Dhanmondi, Dhaka."},
                    "search": {"type": "string", "description": "Partial food name search, e.g. rice, milk, bread."},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_expiring_donations",
            "description": "Find active (pending or approved) donations expiring within a given number of days from today.",
            "parameters": {
                "type": "object",
                "properties": {
                    "within_days": {
                        "type": "integer",
                        "description": "Number of days ahead to check (default 3).",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_donation_summary",
            "description": "Get overall counts of donations by status, total quantity, and how many are expiring within 3 days.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_food_requests",
            "description": "List community food requests from shelters and organizations, optionally filtered by urgency, status, or location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "urgency": {"type": "string", "enum": ["low", "medium", "high"], "description": "Filter by urgency level."},
                    "status": {"type": "string", "description": "Filter by request status, e.g. pending, fulfilled."},
                    "location": {"type": "string", "description": "Partial location match, e.g. Mirpur, Uttara."},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_donation",
            "description": "Create a new food donation record. Admin role required.",
            "parameters": {
                "type": "object",
                "properties": {
                    "food_name": {"type": "string"},
                    "category": {"type": "string"},
                    "quantity": {"type": "number", "description": "Positive numeric quantity."},
                    "unit": {"type": "string", "description": "Unit such as kg, litres, portions, pieces, packets."},
                    "location": {"type": "string"},
                    "expiry_date": {"type": "string", "description": "ISO date in YYYY-MM-DD format."},
                },
                "required": ["food_name", "category", "quantity", "unit", "location", "expiry_date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_donation_status",
            "description": "Update the status of an existing donation by ID. Admin role required.",
            "parameters": {
                "type": "object",
                "properties": {
                    "donation_id": {"type": "integer"},
                    "status": {"type": "string", "enum": ["pending", "approved", "rejected", "cancelled"]},
                },
                "required": ["donation_id", "status"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search SecondServe's SOPs, food safety rules, onboarding, and pricing documents using semantic vector search.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Natural language question or topic to search in the knowledge base."},
                    "limit": {"type": "integer", "description": "Maximum number of document chunks to return (default 4)."},
                },
                "required": ["query"],
            },
        },
    },
]


def _serialize_donation(d: Donation) -> dict[str, Any]:
    return {
        "id": d.id,
        "food_name": d.food_name,
        "category": d.category,
        "quantity": d.quantity,
        "unit": d.unit,
        "location": d.location,
        "expiry_date": d.expiry_date.isoformat(),
        "status": d.status,
    }


async def _tool_list_donations(args: dict, session: AsyncSession, _user: User) -> dict[str, Any]:
    service = DonationService(session)
    items = await service.list(
        category=args.get("category"),
        status=args.get("status"),
        location=args.get("location"),
        search=args.get("search"),
    )
    return {
        "count": len(items),
        "donations": [_serialize_donation(d) for d in items[:25]],
    }


async def _tool_get_expiring_donations(args: dict, session: AsyncSession, _user: User) -> dict[str, Any]:
    within_days = int(args.get("within_days", 3))
    today = date.today()
    cutoff = today + timedelta(days=within_days)
    query = (
        select(Donation)
        .where(
            Donation.status.in_(["pending", "approved"]),
            Donation.expiry_date <= cutoff,
        )
        .order_by(Donation.expiry_date.asc())
    )
    result = await session.execute(query)
    items = result.scalars().all()
    return {
        "as_of": today.isoformat(),
        "within_days": within_days,
        "count": len(items),
        "donations": [
            {
                **_serialize_donation(d),
                "days_remaining": (d.expiry_date - today).days,
            }
            for d in items
        ],
    }


async def _tool_get_donation_summary(_args: dict, session: AsyncSession, _user: User) -> dict[str, Any]:
    service = DonationService(session)
    items = await service.list()
    today = date.today()
    cutoff = today + timedelta(days=3)
    by_status: dict[str, int] = {}
    expiring_soon = 0
    for d in items:
        by_status[d.status] = by_status.get(d.status, 0) + 1
        if d.status in {"pending", "approved"} and today <= d.expiry_date <= cutoff:
            expiring_soon += 1
    return {
        "total_donations": len(items),
        "by_status": by_status,
        "expiring_within_3_days": expiring_soon,
    }


async def _tool_list_food_requests(args: dict, session: AsyncSession, _user: User) -> dict[str, Any]:
    query = select(FoodRequest)
    if args.get("urgency"):
        query = query.where(FoodRequest.urgency == args["urgency"])
    if args.get("status"):
        query = query.where(FoodRequest.status == args["status"])
    if args.get("location"):
        query = query.where(FoodRequest.location.ilike(f"%{args['location']}%"))
    query = query.order_by(FoodRequest.created_at.desc())

    result = await session.execute(query)
    items = result.scalars().all()
    return {
        "count": len(items),
        "food_requests": [
            {
                "id": r.id,
                "location": r.location,
                "required_quantity": r.required_quantity,
                "number_of_people": r.number_of_people,
                "urgency": r.urgency,
                "status": r.status,
            }
            for r in items[:25]
        ],
    }


async def _tool_create_donation(args: dict, session: AsyncSession, current_user: User) -> dict[str, Any]:
    if current_user.role != "admin":
        return {"error": "Forbidden: only admins can create donations."}

    payload = DonationCreate(
        food_name=args["food_name"],
        category=args["category"],
        quantity=float(args["quantity"]),
        unit=args["unit"],
        location=args["location"],
        expiry_date=date.fromisoformat(args["expiry_date"]),
    )
    service = DonationService(session)
    created = await service.create(payload, current_user)
    return {"created": _serialize_donation(created)}


async def _tool_update_donation_status(args: dict, session: AsyncSession, current_user: User) -> dict[str, Any]:
    if current_user.role != "admin":
        return {"error": "Forbidden: only admins can update donation status."}

    service = DonationService(session)
    updated = await service.update(
        int(args["donation_id"]),
        DonationUpdate(status=args["status"]),
    )
    return {"updated": _serialize_donation(updated)}


async def _tool_search_knowledge_base(args: dict, session: AsyncSession, _user: User) -> dict[str, Any]:
    query = str(args.get("query", "")).strip()
    if not query:
        return {"results": [], "note": "Empty search query."}
    limit = int(args.get("limit", 4))
    try:
        service = KnowledgeService(session)
        matches = await service.search(query=query, limit=limit)
        return {
            "count": len(matches),
            "results": [m.model_dump() for m in matches],
        }
    except Exception as exc:
        return {
            "results": [],
            "note": f"Knowledge base search unavailable: {exc}",
        }


_TOOL_HANDLERS = {
    "list_donations": _tool_list_donations,
    "get_expiring_donations": _tool_get_expiring_donations,
    "get_donation_summary": _tool_get_donation_summary,
    "list_food_requests": _tool_list_food_requests,
    "create_donation": _tool_create_donation,
    "update_donation_status": _tool_update_donation_status,
    "search_knowledge_base": _tool_search_knowledge_base,
}


async def execute_tool(
    name: str,
    arguments: dict[str, Any],
    session: AsyncSession,
    current_user: User,
) -> dict[str, Any]:
    """Execute a registered chat tool and return a JSON-serializable dict."""
    handler = _TOOL_HANDLERS.get(name)
    if handler is None:
        return {"error": f"Unknown tool: {name}"}

    try:
        return await handler(arguments, session, current_user)
    except AppError as exc:
        return {"error": exc.message}
    except (KeyError, TypeError, ValueError) as exc:
        return {"error": f"Invalid tool arguments: {exc}"}
