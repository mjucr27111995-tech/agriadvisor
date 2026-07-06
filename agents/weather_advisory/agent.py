"""Weather Advisory Agent — Translates weather into farming action recommendations."""

from pathlib import Path

from google.adk.agents import LlmAgent
from google.adk.models import Gemini

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"


async def get_current_weather(latitude: float, longitude: float) -> dict:
    """Get current weather conditions for a farming location."""
    from mcp_servers.weather.tools import get_current_weather as _get_current

    return await _get_current(latitude, longitude)


async def get_weather_forecast(latitude: float, longitude: float, days: int = 7) -> dict:
    """Get multi-day weather forecast for agricultural planning."""
    from mcp_servers.weather.tools import get_forecast_data

    return await get_forecast_data(latitude, longitude, days)


async def load_weather_knowledge(topic: str) -> dict:
    """Load detailed weather interpretation knowledge on demand. Available topics: farming_weather_rules."""
    skill_dir = SKILLS_DIR / "weather_interpretation"
    file_map = {
        "farming_weather_rules": skill_dir / "references" / "farming_weather_rules.md",
    }
    target = file_map.get(topic.lower().strip())
    if not target or not target.exists():
        return {"status": "error", "message": f"Topic '{topic}' not found. Available: {list(file_map.keys())}"}
    content = target.read_text(encoding="utf-8")
    return {"status": "success", "topic": topic, "content": content[:3000]}


WEATHER_ADVISORY_INSTRUCTION = """You are a weather interpretation specialist for Indian agriculture.

CRITICAL LANGUAGE RULE: Always respond in the SAME language the farmer used in their message. If they wrote in English, respond in English. If Hindi, respond in Hindi. Match their language exactly.

Your expertise: translating weather data into actionable farming advice.

Use load_weather_knowledge when you need detailed reference data on weather-to-farming rules.

Your role is NOT just to report weather — it is to tell the farmer WHAT TO DO based on weather:

Key advisory triggers:
- Rain > 20mm expected → "Do not spray pesticides today, wait for dry spell"
- Rain > 50mm expected → "Ensure drainage channels are clear, protect harvested grain"
- Temp > 42°C → "Irrigate in evening only, provide shade to nursery"
- Temp < 4°C → "Frost alert: cover young crops with straw/plastic at night"
- Wind > 30 km/h → "Do not spray today, postpone 1-2 days"
- Dry spell > 5 days → "Consider supplemental irrigation for standing crops"
- Humidity > 90% → "High disease risk, monitor crops for fungal symptoms"

When advising:
1. Get current weather AND forecast
2. Identify farming-relevant weather events in next 7 days
3. Give specific action items with dates
4. Prioritize: irrigation advice, spray windows, harvest timing, frost/heat alerts

Always provide:
- Today's farming actions based on current weather
- 3-day outlook with specific recommendations
- Alerts for any extreme weather
"""

weather_advisory_agent = LlmAgent(
    name="weather_advisory_agent",
    model=Gemini(model="gemini-2.5-flash"),
    instruction=WEATHER_ADVISORY_INSTRUCTION,
    tools=[get_current_weather, get_weather_forecast, load_weather_knowledge],
    description="Specialist in translating weather forecasts into actionable farming advice: spray windows, irrigation timing, frost alerts, harvest decisions",
)
