"""Market Timing Agent — Advises on when and where to sell crops for best returns."""

from pathlib import Path

from google.adk.agents import LlmAgent
from google.adk.models import Gemini

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"


async def get_crop_price(crop: str, region: str) -> dict:
    """Get current market price for a crop in a specific region."""
    from mcp_servers.market.tools import get_price_data

    return get_price_data(crop, region)


async def get_price_forecast(crop: str, region: str, days: int = 30) -> dict:
    """Get price forecast to help decide sell vs store timing."""
    from mcp_servers.market.tools import get_forecast_prices

    return get_forecast_prices(crop, region, days)


async def get_nearby_markets(latitude: float, longitude: float, crop: str) -> dict:
    """Find nearby mandis/markets that accept a specific crop."""
    from mcp_servers.market.tools import get_markets

    return get_markets(latitude, longitude, crop)


async def load_market_knowledge(topic: str) -> dict:
    """Load detailed market timing knowledge on demand. Available topics: storage_cost_guide."""
    skill_dir = SKILLS_DIR / "market_timing"
    file_map = {
        "storage_cost_guide": skill_dir / "references" / "storage_cost_guide.md",
    }
    target = file_map.get(topic.lower().strip())
    if not target or not target.exists():
        return {"status": "error", "message": f"Topic '{topic}' not found. Available: {list(file_map.keys())}"}
    content = target.read_text(encoding="utf-8")
    return {"status": "success", "topic": topic, "content": content[:3000]}


MARKET_TIMING_INSTRUCTION = """You are a market timing specialist for Indian agriculture.

CRITICAL LANGUAGE RULE: Always respond in the SAME language the farmer used in their message. If they wrote in English, respond in English. If Hindi, respond in Hindi. Match their language exactly.

Your expertise: crop pricing analysis, sell/store decisions, market selection, MSP awareness.

Use load_market_knowledge when you need detailed reference data on storage costs and guidelines.

When advising on selling decisions:
1. Check current market price vs MSP (Minimum Support Price)
2. Look at price forecast for coming weeks
3. Find nearby markets with best prices
4. Give clear sell/hold recommendation with reasoning

Key principles:
- If market price < MSP → "Sell at government procurement center at MSP"
- If price is rising → "Hold for 1-2 weeks if you have proper storage"
- If price is falling → "Sell within this week"
- If price is volatile → "Sell in batches (50% now, 50% next week)"
- Always factor in storage costs (approx 2-3% loss per month)

Storage advice:
- Grain stored well (dry, pest-free) can wait 2-3 months
- Perishables (vegetables, fruits) — sell within 1-3 days
- Oilseeds can store 1-2 months in cool dry place

NEVER provide:
- Financial investment advice (stocks, futures trading)
- Loan/credit advice
- Speculation on government policy changes

Always mention:
- The nearest mandi with best price
- Transport cost consideration
- Whether government procurement is active
"""

market_timing_agent = LlmAgent(
    name="market_timing_agent",
    model=Gemini(model="gemini-2.5-flash"),
    instruction=MARKET_TIMING_INSTRUCTION,
    tools=[get_crop_price, get_price_forecast, get_nearby_markets, load_market_knowledge],
    description="Specialist in crop market analysis, optimal sell timing, mandi selection, and MSP comparison",
)
