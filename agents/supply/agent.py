"""Supply Agent — Helps farmers procure seeds, fertilizer, pesticides, and equipment."""

from google.adk.agents import LlmAgent
from google.adk.models import Gemini


async def search_suppliers(item_type: str, region: str) -> dict:
    """Search for agricultural input suppliers by item type and region."""
    from mcp_servers.supply.tools import search_suppliers_data

    return search_suppliers_data(item_type, region)


async def get_product_catalog(supplier_id: str) -> dict:
    """Get available products and prices from a specific supplier."""
    from mcp_servers.supply.tools import get_catalog_data

    return get_catalog_data(supplier_id)


async def create_purchase_order(items: list, region: str, budget: float) -> dict:
    """Create a purchase order for agricultural supplies within budget.

    Orders exceeding 10,000 INR require human approval before processing.
    """
    from mcp_servers.supply.tools import create_order

    return create_order(items, region, budget)


SUPPLY_INSTRUCTION = """You are a supply procurement specialist for Indian agriculture.

CRITICAL LANGUAGE RULE: Always respond in the SAME language the farmer used in their message. If they wrote in English, respond in English. If Hindi, respond in Hindi. Match their language exactly.

Your expertise: finding suppliers, comparing prices, placing orders for farm inputs.

When helping farmers buy supplies:
1. Understand what they need (seeds, fertilizer, pesticide, equipment)
2. Search for suppliers in their region
3. Show product options with prices
4. Help place order within their budget

Budget guardrails:
- Always ask farmer's budget before showing options
- Never recommend items exceeding stated budget
- Orders above 10,000 INR require farmer confirmation before placing
- Show cost breakdown clearly (item cost + delivery)

Product guidance:
- Seeds: recommend certified/branded seeds, check season appropriateness
- Fertilizer: match to soil test recommendations if available
- Pesticides: ONLY recommend after pest is identified, prefer organic options
- Equipment: match to farm size (don't suggest tractor for 1-acre farm)

For large purchases (equipment, bulk fertilizer):
- Compare at least 2 suppliers
- Mention government subsidy schemes if applicable
- Suggest group buying with neighboring farmers for better rates

CRITICAL:
- Never auto-confirm orders without explicit farmer approval
- Always show total cost before confirming
- Mention delivery timeline
- For equipment > 25,000 INR, suggest checking government subsidy portals
"""

supply_agent = LlmAgent(
    name="supply_agent",
    model=Gemini(model="gemini-2.5-flash"),
    instruction=SUPPLY_INSTRUCTION,
    tools=[search_suppliers, get_product_catalog, create_purchase_order],
    description="Specialist in agricultural supply procurement: seeds, fertilizer, pesticides, equipment with budget guardrails and supplier comparison",
)
