"""Supply MCP Server — Simulates agricultural supply procurement with UCP patterns."""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

server = Server("agriadvisor-supply")

HUMAN_APPROVAL_THRESHOLD_INR = 5000

SUPPLIERS: dict[str, dict[str, Any]] = {
    "SUP-001": {
        "id": "SUP-001",
        "name": "KrishiSeeds India",
        "item_types": ["seeds"],
        "regions": ["punjab", "haryana", "uttar_pradesh"],
        "rating": 4.5,
        "delivery_days": 3,
    },
    "SUP-002": {
        "id": "SUP-002",
        "name": "FertilGrow Agro",
        "item_types": ["fertilizer"],
        "regions": ["punjab", "haryana", "uttar_pradesh", "maharashtra", "karnataka"],
        "rating": 4.2,
        "delivery_days": 5,
    },
    "SUP-003": {
        "id": "SUP-003",
        "name": "CropShield Chemicals",
        "item_types": ["pesticides"],
        "regions": ["maharashtra", "karnataka", "punjab"],
        "rating": 4.0,
        "delivery_days": 4,
    },
    "SUP-004": {
        "id": "SUP-004",
        "name": "Desi Seeds Co",
        "item_types": ["seeds"],
        "regions": ["maharashtra", "karnataka"],
        "rating": 4.3,
        "delivery_days": 2,
    },
    "SUP-005": {
        "id": "SUP-005",
        "name": "BharatFert Solutions",
        "item_types": ["fertilizer", "pesticides"],
        "regions": ["uttar_pradesh", "haryana", "punjab"],
        "rating": 3.9,
        "delivery_days": 6,
    },
}

PRODUCT_CATALOGS: dict[str, list[dict[str, Any]]] = {
    "SUP-001": [
        {"product_id": "P-101", "name": "Wheat HD-2967 Seeds", "unit": "kg", "price_per_unit": 85, "min_order": 10},
        {"product_id": "P-102", "name": "Rice PR-126 Seeds", "unit": "kg", "price_per_unit": 120, "min_order": 5},
        {"product_id": "P-103", "name": "Maize Hybrid Seeds", "unit": "kg", "price_per_unit": 350, "min_order": 2},
        {"product_id": "P-104", "name": "Mustard Seeds (Pusa Bold)", "unit": "kg", "price_per_unit": 180, "min_order": 5},
    ],
    "SUP-002": [
        {"product_id": "P-201", "name": "DAP Fertilizer", "unit": "bag (50kg)", "price_per_unit": 1350, "min_order": 1},
        {"product_id": "P-202", "name": "Urea (Neem Coated)", "unit": "bag (45kg)", "price_per_unit": 267, "min_order": 2},
        {"product_id": "P-203", "name": "NPK 20-20-20", "unit": "bag (50kg)", "price_per_unit": 1450, "min_order": 1},
        {"product_id": "P-204", "name": "Zinc Sulphate", "unit": "kg", "price_per_unit": 65, "min_order": 5},
    ],
    "SUP-003": [
        {"product_id": "P-301", "name": "Chlorpyrifos 20% EC", "unit": "litre", "price_per_unit": 450, "min_order": 1},
        {"product_id": "P-302", "name": "Imidacloprid 17.8% SL", "unit": "250ml", "price_per_unit": 320, "min_order": 1},
        {"product_id": "P-303", "name": "Mancozeb 75% WP", "unit": "kg", "price_per_unit": 550, "min_order": 1},
    ],
    "SUP-004": [
        {"product_id": "P-401", "name": "Cotton BT Hybrid Seeds", "unit": "packet (450g)", "price_per_unit": 800, "min_order": 1},
        {"product_id": "P-402", "name": "Soybean JS-9560 Seeds", "unit": "kg", "price_per_unit": 95, "min_order": 10},
        {"product_id": "P-403", "name": "Ragi (Finger Millet) Seeds", "unit": "kg", "price_per_unit": 60, "min_order": 5},
    ],
    "SUP-005": [
        {"product_id": "P-501", "name": "SSP Fertilizer", "unit": "bag (50kg)", "price_per_unit": 450, "min_order": 2},
        {"product_id": "P-502", "name": "Potash (MOP)", "unit": "bag (50kg)", "price_per_unit": 1700, "min_order": 1},
        {"product_id": "P-503", "name": "Neem Oil (Organic Pesticide)", "unit": "litre", "price_per_unit": 380, "min_order": 1},
    ],
}

_orders: dict[str, dict[str, Any]] = {}


def _find_region_from_name(region: str) -> str:
    """Normalize region input to internal key."""
    normalized = region.lower().strip().replace(" ", "_")
    valid_regions = {"punjab", "haryana", "uttar_pradesh", "maharashtra", "karnataka"}
    if normalized in valid_regions:
        return normalized
    for valid in valid_regions:
        if normalized in valid or valid in normalized:
            return valid
    return normalized


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="search_suppliers",
            description="Search for agricultural input suppliers by item type and region (UCP catalog discovery)",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_type": {
                        "type": "string",
                        "description": "Type of item: seeds, fertilizer, or pesticides",
                        "enum": ["seeds", "fertilizer", "pesticides"],
                    },
                    "region": {
                        "type": "string",
                        "description": "Region name (e.g., punjab, haryana, uttar_pradesh, maharashtra, karnataka)",
                    },
                },
                "required": ["item_type", "region"],
            },
        ),
        Tool(
            name="get_product_catalog",
            description="Get product catalog with prices from a specific supplier",
            inputSchema={
                "type": "object",
                "properties": {
                    "supplier_id": {
                        "type": "string",
                        "description": "Supplier ID (e.g., SUP-001)",
                    },
                },
                "required": ["supplier_id"],
            },
        ),
        Tool(
            name="create_purchase_order",
            description="Create a purchase order with AP2-style budget mandate enforcement",
            inputSchema={
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "description": "List of items to order",
                        "items": {
                            "type": "object",
                            "properties": {
                                "product_id": {"type": "string", "description": "Product ID from catalog"},
                                "supplier_id": {"type": "string", "description": "Supplier ID"},
                                "quantity": {"type": "integer", "description": "Quantity to order", "minimum": 1},
                            },
                            "required": ["product_id", "supplier_id", "quantity"],
                        },
                    },
                    "farmer_region": {
                        "type": "string",
                        "description": "Farmer's region for delivery",
                    },
                    "budget_limit": {
                        "type": "number",
                        "description": "Maximum budget in INR",
                        "minimum": 0,
                    },
                },
                "required": ["items", "farmer_region", "budget_limit"],
            },
        ),
        Tool(
            name="check_order_status",
            description="Check the status of an existing purchase order",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order ID returned from create_purchase_order",
                    },
                },
                "required": ["order_id"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    try:
        if name == "search_suppliers":
            return _handle_search_suppliers(arguments)
        elif name == "get_product_catalog":
            return _handle_get_catalog(arguments)
        elif name == "create_purchase_order":
            return _handle_create_order(arguments)
        elif name == "check_order_status":
            return _handle_check_status(arguments)
        else:
            return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]
    except KeyError as e:
        return [TextContent(type="text", text=json.dumps({"error": f"Missing required field: {e}"}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": f"Supply service error: {str(e)}"}))]


def _handle_search_suppliers(args: dict[str, Any]) -> list[TextContent]:
    item_type: str = args["item_type"].lower().strip()
    region = _find_region_from_name(args["region"])

    matching_suppliers = []
    for supplier in SUPPLIERS.values():
        if item_type in supplier["item_types"] and region in supplier["regions"]:
            matching_suppliers.append({
                "supplier_id": supplier["id"],
                "name": supplier["name"],
                "rating": supplier["rating"],
                "delivery_days": supplier["delivery_days"],
                "item_types": supplier["item_types"],
            })

    matching_suppliers.sort(key=lambda s: s["rating"], reverse=True)

    result = {
        "query": {"item_type": item_type, "region": region},
        "suppliers_found": len(matching_suppliers),
        "suppliers": matching_suppliers,
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


def _handle_get_catalog(args: dict[str, Any]) -> list[TextContent]:
    supplier_id: str = args["supplier_id"].upper().strip()

    if supplier_id not in SUPPLIERS:
        return [TextContent(type="text", text=json.dumps({
            "error": f"Supplier '{supplier_id}' not found",
            "available_suppliers": list(SUPPLIERS.keys()),
        }))]

    supplier = SUPPLIERS[supplier_id]
    products = PRODUCT_CATALOGS.get(supplier_id, [])

    result = {
        "supplier": {
            "id": supplier["id"],
            "name": supplier["name"],
            "rating": supplier["rating"],
            "delivery_days": supplier["delivery_days"],
        },
        "products": products,
        "currency": "INR",
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


def _handle_create_order(args: dict[str, Any]) -> list[TextContent]:
    items: list[dict[str, Any]] = args["items"]
    farmer_region = _find_region_from_name(args["farmer_region"])
    budget_limit: float = args["budget_limit"]

    if not items:
        return [TextContent(type="text", text=json.dumps({"error": "Order must contain at least one item"}))]

    order_lines: list[dict[str, Any]] = []
    total_amount = 0.0
    validation_errors: list[str] = []

    for item in items:
        supplier_id = item["supplier_id"].upper().strip()
        product_id = item["product_id"].upper().strip()
        quantity = item["quantity"]

        if supplier_id not in PRODUCT_CATALOGS:
            validation_errors.append(f"Unknown supplier: {supplier_id}")
            continue

        catalog = PRODUCT_CATALOGS[supplier_id]
        product = next((p for p in catalog if p["product_id"] == product_id), None)

        if product is None:
            validation_errors.append(f"Product {product_id} not found in {supplier_id} catalog")
            continue

        if quantity < product["min_order"]:
            validation_errors.append(
                f"{product['name']}: minimum order is {product['min_order']} {product['unit']}"
            )
            continue

        line_total = product["price_per_unit"] * quantity
        total_amount += line_total
        order_lines.append({
            "product_id": product["product_id"],
            "product_name": product["name"],
            "supplier_id": supplier_id,
            "quantity": quantity,
            "unit": product["unit"],
            "unit_price": product["price_per_unit"],
            "line_total": line_total,
        })

    if validation_errors:
        return [TextContent(type="text", text=json.dumps({
            "error": "Order validation failed",
            "validation_errors": validation_errors,
        }, indent=2))]

    if total_amount > budget_limit:
        return [TextContent(type="text", text=json.dumps({
            "error": "Budget mandate violated",
            "mandate_type": "AP2_BUDGET_LIMIT",
            "budget_limit_inr": budget_limit,
            "order_total_inr": total_amount,
            "overage_inr": round(total_amount - budget_limit, 2),
            "recommendation": "Reduce quantities or remove items to fit within budget",
        }, indent=2))]

    requires_approval = total_amount > HUMAN_APPROVAL_THRESHOLD_INR
    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"

    order: dict[str, Any] = {
        "order_id": order_id,
        "status": "pending_approval" if requires_approval else "confirmed",
        "farmer_region": farmer_region,
        "items": order_lines,
        "total_amount_inr": round(total_amount, 2),
        "budget_limit_inr": budget_limit,
        "requires_human_approval": requires_approval,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }

    if requires_approval:
        order["approval_reason"] = (
            f"Order total ({total_amount:.2f} INR) exceeds auto-approval threshold "
            f"({HUMAN_APPROVAL_THRESHOLD_INR} INR)"
        )

    _orders[order_id] = order

    result = {
        "order_id": order_id,
        "status": order["status"],
        "total_amount_inr": order["total_amount_inr"],
        "requires_human_approval": requires_approval,
        "items_count": len(order_lines),
        "estimated_delivery_days": max(
            (SUPPLIERS.get(line["supplier_id"], {}).get("delivery_days", 7) for line in order_lines),
            default=7,
        ),
    }

    if requires_approval:
        result["approval_reason"] = order["approval_reason"]
        result["next_step"] = "Awaiting human approval before processing"
    else:
        result["next_step"] = "Order confirmed and will be dispatched"

    return [TextContent(type="text", text=json.dumps(result, indent=2))]


def _handle_check_status(args: dict[str, Any]) -> list[TextContent]:
    order_id: str = args["order_id"].upper().strip()

    if order_id not in _orders:
        return [TextContent(type="text", text=json.dumps({
            "error": f"Order '{order_id}' not found",
            "suggestion": "Verify the order ID returned from create_purchase_order",
        }))]

    order = _orders[order_id]

    result = {
        "order_id": order["order_id"],
        "status": order["status"],
        "total_amount_inr": order["total_amount_inr"],
        "farmer_region": order["farmer_region"],
        "items_count": len(order["items"]),
        "requires_human_approval": order["requires_human_approval"],
        "created_at": order["created_at"],
    }

    if order.get("approval_reason"):
        result["approval_reason"] = order["approval_reason"]

    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
