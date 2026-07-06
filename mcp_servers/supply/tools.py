"""Supply chain tool bridge — supplier search, catalogs, and ordering."""

from typing import Any
from datetime import date, timedelta
import uuid


SUPPLIERS: list[dict[str, Any]] = [
    {
        "id": "SUP-001",
        "name": "KrishiMart Agro Supplies",
        "region": "North India",
        "types": ["seeds", "fertilizer", "pesticides"],
        "rating": 4.5,
        "delivery_days": 3,
        "min_order_inr": 500,
    },
    {
        "id": "SUP-002",
        "name": "Nandi Agri Solutions",
        "region": "South India",
        "types": ["seeds", "fertilizer", "equipment"],
        "rating": 4.2,
        "delivery_days": 4,
        "min_order_inr": 1000,
    },
    {
        "id": "SUP-003",
        "name": "Green Valley Seeds",
        "region": "West India",
        "types": ["seeds"],
        "rating": 4.8,
        "delivery_days": 2,
        "min_order_inr": 300,
    },
    {
        "id": "SUP-004",
        "name": "FarmTech Equipment",
        "region": "Pan India",
        "types": ["equipment", "irrigation"],
        "rating": 4.0,
        "delivery_days": 7,
        "min_order_inr": 5000,
    },
    {
        "id": "SUP-005",
        "name": "BioProtect Organics",
        "region": "Pan India",
        "types": ["pesticides", "fertilizer"],
        "rating": 4.6,
        "delivery_days": 3,
        "min_order_inr": 800,
    },
]

CATALOGS: dict[str, list[dict[str, Any]]] = {
    "SUP-001": [
        {"sku": "S-WH-001", "name": "HD-2967 Wheat Seeds (10kg)", "price_inr": 450, "category": "seeds"},
        {"sku": "S-RC-001", "name": "Pusa Basmati 1121 (5kg)", "price_inr": 380, "category": "seeds"},
        {"sku": "F-UR-001", "name": "Urea 50kg Bag", "price_inr": 267, "category": "fertilizer"},
        {"sku": "F-DA-001", "name": "DAP 50kg Bag", "price_inr": 1350, "category": "fertilizer"},
        {"sku": "P-IM-001", "name": "Imidacloprid 200SL (500ml)", "price_inr": 420, "category": "pesticides"},
    ],
    "SUP-002": [
        {"sku": "S-RG-001", "name": "Ragi Seeds MTU-1010 (5kg)", "price_inr": 320, "category": "seeds"},
        {"sku": "F-NP-001", "name": "NPK 19:19:19 (25kg)", "price_inr": 950, "category": "fertilizer"},
        {"sku": "E-SP-001", "name": "Knapsack Sprayer 16L", "price_inr": 1800, "category": "equipment"},
    ],
    "SUP-003": [
        {"sku": "S-CT-001", "name": "BT Cotton Seeds (450g pack)", "price_inr": 830, "category": "seeds"},
        {"sku": "S-SB-001", "name": "JS-9560 Soybean Seeds (10kg)", "price_inr": 650, "category": "seeds"},
        {"sku": "S-MZ-001", "name": "Pioneer Maize Hybrid (4kg)", "price_inr": 1100, "category": "seeds"},
    ],
    "SUP-004": [
        {"sku": "E-DR-001", "name": "Drip Irrigation Kit (1 acre)", "price_inr": 25000, "category": "irrigation"},
        {"sku": "E-SP-002", "name": "Battery Sprayer 12L", "price_inr": 3500, "category": "equipment"},
        {"sku": "E-TL-001", "name": "Mini Tiller 2HP", "price_inr": 45000, "category": "equipment"},
    ],
    "SUP-005": [
        {"sku": "P-NM-001", "name": "Neem Oil 1L (Organic)", "price_inr": 350, "category": "pesticides"},
        {"sku": "P-TR-001", "name": "Trichoderma (1kg)", "price_inr": 280, "category": "pesticides"},
        {"sku": "F-VC-001", "name": "Vermicompost 50kg", "price_inr": 600, "category": "fertilizer"},
    ],
}

BUDGET_APPROVAL_THRESHOLD_INR = 10000


def search_suppliers_data(item_type: str, region: str) -> dict[str, Any]:
    """Search for suppliers by item type and region.

    Returns matching suppliers with ratings and delivery estimates.
    """
    try:
        item_lower = item_type.lower().strip()
        region_lower = region.lower().strip()

        matches = [
            s for s in SUPPLIERS
            if item_lower in s["types"]
            and (region_lower in s["region"].lower() or s["region"] == "Pan India")
        ]

        if not matches:
            matches = [s for s in SUPPLIERS if item_lower in s["types"]]

        return {
            "status": "success",
            "query": {"item_type": item_type, "region": region},
            "suppliers_found": len(matches),
            "suppliers": [
                {
                    "id": s["id"],
                    "name": s["name"],
                    "region": s["region"],
                    "rating": s["rating"],
                    "delivery_days": s["delivery_days"],
                    "min_order_inr": s["min_order_inr"],
                }
                for s in sorted(matches, key=lambda x: -x["rating"])
            ],
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "SUP-INT-001",
            "message": f"Supplier search failed: {str(e)}",
        }


def get_catalog_data(supplier_id: str) -> dict[str, Any]:
    """Get product catalog for a specific supplier.

    Returns available products with prices and SKUs.
    """
    try:
        supplier_id = supplier_id.upper().strip()
        if supplier_id not in CATALOGS:
            return {
                "status": "error",
                "error_code": "SUP-NOT-001",
                "message": f"Supplier '{supplier_id}' not found. Available: {list(CATALOGS.keys())}",
            }

        supplier = next((s for s in SUPPLIERS if s["id"] == supplier_id), None)

        return {
            "status": "success",
            "supplier_id": supplier_id,
            "supplier_name": supplier["name"] if supplier else "Unknown",
            "products": CATALOGS[supplier_id],
            "product_count": len(CATALOGS[supplier_id]),
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "SUP-INT-002",
            "message": f"Catalog retrieval failed: {str(e)}",
        }


def create_order(
    items: list[dict[str, Any]], region: str, budget: float
) -> dict[str, Any]:
    """Create a purchase order for agricultural supplies.

    Validates budget, checks item availability, and returns order summary.
    Requires human approval for orders exceeding threshold.
    """
    try:
        if not items:
            return {
                "status": "error",
                "error_code": "SUP-VAL-001",
                "message": "Order must contain at least one item",
            }

        total_cost = sum(
            item.get("price_inr", 0) * item.get("quantity", 1) for item in items
        )

        if total_cost > budget:
            return {
                "status": "error",
                "error_code": "SUP-VAL-002",
                "message": f"Order total ({total_cost} INR) exceeds budget ({budget} INR)",
                "total_cost_inr": total_cost,
                "budget_inr": budget,
            }

        requires_approval = total_cost > BUDGET_APPROVAL_THRESHOLD_INR
        order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        estimated_delivery = (date.today() + timedelta(days=5)).isoformat()

        return {
            "status": "pending_approval" if requires_approval else "confirmed",
            "order_id": order_id,
            "items": items,
            "total_cost_inr": total_cost,
            "budget_inr": budget,
            "budget_remaining_inr": budget - total_cost,
            "region": region,
            "estimated_delivery": estimated_delivery,
            "requires_human_approval": requires_approval,
            "approval_reason": (
                f"Order exceeds {BUDGET_APPROVAL_THRESHOLD_INR} INR threshold"
                if requires_approval
                else None
            ),
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "SUP-INT-003",
            "message": f"Order creation failed: {str(e)}",
        }
