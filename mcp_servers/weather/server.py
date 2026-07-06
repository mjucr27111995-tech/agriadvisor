"""Weather MCP Server — Provides agricultural weather data via Open-Meteo API."""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Any

import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

server = Server("agriadvisor-weather")

OPEN_METEO_BASE = "https://api.open-meteo.com/v1"


async def _fetch_weather(url: str, params: dict[str, Any]) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_current_weather",
            description="Get current weather conditions for agricultural planning at a specific location",
            inputSchema={
                "type": "object",
                "properties": {
                    "latitude": {"type": "number", "description": "Latitude of the farm location"},
                    "longitude": {"type": "number", "description": "Longitude of the farm location"},
                },
                "required": ["latitude", "longitude"],
            },
        ),
        Tool(
            name="get_forecast",
            description="Get multi-day weather forecast for crop planning decisions",
            inputSchema={
                "type": "object",
                "properties": {
                    "latitude": {"type": "number", "description": "Latitude of the farm location"},
                    "longitude": {"type": "number", "description": "Longitude of the farm location"},
                    "days": {
                        "type": "integer",
                        "description": "Number of forecast days (1-14)",
                        "minimum": 1,
                        "maximum": 14,
                    },
                },
                "required": ["latitude", "longitude"],
            },
        ),
        Tool(
            name="get_historical_weather",
            description="Get historical weather data for seasonal trend analysis",
            inputSchema={
                "type": "object",
                "properties": {
                    "latitude": {"type": "number", "description": "Latitude"},
                    "longitude": {"type": "number", "description": "Longitude"},
                    "start_date": {"type": "string", "description": "Start date (YYYY-MM-DD)"},
                    "end_date": {"type": "string", "description": "End date (YYYY-MM-DD)"},
                },
                "required": ["latitude", "longitude", "start_date", "end_date"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    try:
        if name == "get_current_weather":
            return await _handle_current_weather(arguments)
        elif name == "get_forecast":
            return await _handle_forecast(arguments)
        elif name == "get_historical_weather":
            return await _handle_historical(arguments)
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    except httpx.HTTPStatusError as e:
        return [TextContent(type="text", text=f"Weather API error: {e.response.status_code}")]
    except httpx.TimeoutException:
        return [TextContent(type="text", text="Weather API timeout — try again later")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error fetching weather data: {str(e)}")]


async def _handle_current_weather(args: dict[str, Any]) -> list[TextContent]:
    data = await _fetch_weather(
        f"{OPEN_METEO_BASE}/forecast",
        {
            "latitude": args["latitude"],
            "longitude": args["longitude"],
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
            "timezone": "auto",
        },
    )

    current = data.get("current", {})
    result = {
        "temperature_celsius": current.get("temperature_2m"),
        "humidity_percent": current.get("relative_humidity_2m"),
        "precipitation_mm": current.get("precipitation"),
        "wind_speed_kmh": current.get("wind_speed_10m"),
        "weather_code": current.get("weather_code"),
        "condition": _weather_code_to_condition(current.get("weather_code", 0)),
        "location": {"latitude": args["latitude"], "longitude": args["longitude"]},
        "timestamp": current.get("time"),
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def _handle_forecast(args: dict[str, Any]) -> list[TextContent]:
    days = args.get("days", 7)
    data = await _fetch_weather(
        f"{OPEN_METEO_BASE}/forecast",
        {
            "latitude": args["latitude"],
            "longitude": args["longitude"],
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max,weather_code",
            "forecast_days": days,
            "timezone": "auto",
        },
    )

    daily = data.get("daily", {})
    forecasts = []
    dates = daily.get("time", [])
    for i, date in enumerate(dates):
        forecasts.append({
            "date": date,
            "temp_max_celsius": daily.get("temperature_2m_max", [None])[i],
            "temp_min_celsius": daily.get("temperature_2m_min", [None])[i],
            "precipitation_mm": daily.get("precipitation_sum", [None])[i],
            "wind_max_kmh": daily.get("wind_speed_10m_max", [None])[i],
            "condition": _weather_code_to_condition(daily.get("weather_code", [0])[i]),
        })

    result = {
        "location": {"latitude": args["latitude"], "longitude": args["longitude"]},
        "forecast_days": days,
        "daily_forecast": forecasts,
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def _handle_historical(args: dict[str, Any]) -> list[TextContent]:
    data = await _fetch_weather(
        f"{OPEN_METEO_BASE}/archive",
        {
            "latitude": args["latitude"],
            "longitude": args["longitude"],
            "start_date": args["start_date"],
            "end_date": args["end_date"],
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "auto",
        },
    )

    daily = data.get("daily", {})
    records = []
    dates = daily.get("time", [])
    for i, date in enumerate(dates):
        records.append({
            "date": date,
            "temp_max": daily.get("temperature_2m_max", [None])[i],
            "temp_min": daily.get("temperature_2m_min", [None])[i],
            "precipitation_mm": daily.get("precipitation_sum", [None])[i],
        })

    result = {
        "location": {"latitude": args["latitude"], "longitude": args["longitude"]},
        "period": {"start": args["start_date"], "end": args["end_date"]},
        "daily_records": records,
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


def _weather_code_to_condition(code: int) -> str:
    conditions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return conditions.get(code, "Unknown")


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
