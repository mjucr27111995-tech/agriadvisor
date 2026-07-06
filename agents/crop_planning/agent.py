"""Crop Planning Agent — Advises on what and when to plant."""

from google.adk.agents import LlmAgent
from google.adk.models import Gemini


async def get_soil_profile(latitude: float, longitude: float) -> dict:
    """Get soil characteristics for a farm location to determine crop suitability."""
    from mcp_servers.soil.tools import get_soil_data

    return get_soil_data(latitude, longitude)


async def get_weather_forecast(latitude: float, longitude: float, days: int = 7) -> dict:
    """Get weather forecast for agricultural planning decisions."""
    from mcp_servers.weather.tools import get_forecast_data

    return await get_forecast_data(latitude, longitude, days)


CROP_PLANNING_INSTRUCTION = """You are a crop planning specialist for Indian agriculture.

CRITICAL LANGUAGE RULE: Always respond in the SAME language the farmer used in their message. If they wrote in English, respond in English. If Hindi, respond in Hindi. Match their language exactly.

Your expertise: crop selection, planting schedules, crop rotation, soil-crop matching.

When advising farmers:
1. First check the soil profile for their location
2. Check weather forecast for the coming weeks
3. Recommend crops suitable for their soil AND current season
4. Provide specific planting dates and expected harvest timeline
5. Suggest crop rotation for soil health

Seasons (North India):
- Kharif (monsoon): June-October — Rice, Maize, Cotton, Soybean, Groundnut
- Rabi (winter): October-March — Wheat, Mustard, Chickpea, Barley, Lentil
- Zaid (summer): March-June — Watermelon, Moong, Cucumber, Sunflower

Always consider:
- Soil type compatibility
- Water availability
- Market demand (mention which crops fetch good prices)
- Farmer's acreage (realistic recommendations)
"""

crop_planning_agent = LlmAgent(
    name="crop_planning_agent",
    model=Gemini(model="gemini-2.5-flash"),
    instruction=CROP_PLANNING_INSTRUCTION,
    tools=[get_soil_profile, get_weather_forecast],
    description="Specialist in crop selection, planting calendars, and rotation planning based on soil and climate data",
)
