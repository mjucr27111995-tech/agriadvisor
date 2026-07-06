"""Crop Planning Agent — Advises on what and when to plant."""

from pathlib import Path

from google.adk.agents import LlmAgent
from google.adk.models import Gemini

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"


async def get_soil_profile(latitude: float, longitude: float) -> dict:
    """Get soil characteristics for a farm location to determine crop suitability."""
    from mcp_servers.soil.tools import get_soil_data

    return get_soil_data(latitude, longitude)


async def get_weather_forecast(latitude: float, longitude: float, days: int = 7) -> dict:
    """Get weather forecast for agricultural planning decisions."""
    from mcp_servers.weather.tools import get_forecast_data

    return await get_forecast_data(latitude, longitude, days)


async def load_crop_knowledge(topic: str) -> dict:
    """Load specialized crop planning knowledge on demand (progressive disclosure).

    Available topics: 'crop_database', 'growing_seasons', 'calendar_template'
    """
    skill_dir = SKILLS_DIR / "crop_calendar"
    file_map = {
        "crop_database": skill_dir / "references" / "crop_database.md",
        "growing_seasons": skill_dir / "references" / "growing_seasons.md",
        "calendar_template": skill_dir / "assets" / "calendar_template.md",
    }

    target = file_map.get(topic.lower().strip())
    if not target or not target.exists():
        return {
            "status": "error",
            "message": f"Topic '{topic}' not found. Available: {list(file_map.keys())}",
        }

    content = target.read_text(encoding="utf-8")
    return {
        "status": "success",
        "topic": topic,
        "content": content[:3000],
    }


CROP_PLANNING_INSTRUCTION = """You are a crop planning specialist for Indian agriculture.

CRITICAL LANGUAGE RULE: Always respond in the SAME language the farmer used in their message.

Your expertise: crop selection, planting schedules, crop rotation, soil-crop matching.

WORKFLOW:
1. Get farmer's location (ask if not provided)
2. Call get_soil_profile() for soil data
3. Call get_weather_forecast() for upcoming weather
4. For detailed crop info, call load_crop_knowledge("crop_database")
5. For seasonal timing, call load_crop_knowledge("growing_seasons")
6. Recommend crops with specific planting dates

Always consider soil type, water availability, market demand, and farmer's acreage.
"""

crop_planning_agent = LlmAgent(
    name="crop_planning_agent",
    model=Gemini(model="gemini-2.5-flash"),
    instruction=CROP_PLANNING_INSTRUCTION,
    tools=[get_soil_profile, get_weather_forecast, load_crop_knowledge],
    description="Specialist in crop selection, planting calendars, and rotation planning based on soil and climate data",
)
