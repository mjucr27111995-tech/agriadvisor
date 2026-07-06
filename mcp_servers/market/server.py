"""Market Price MCP Server — Provides crop market pricing data."""

import asyncio
import json
import math
from datetime import datetime, timedelta
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

server = Server("agriadvisor-market")

CROP_BASE_PRICES: dict[str, dict[str, Any]] = {
    "rice": {"price_per_quintal": 2200, "unit": "INR/quintal", "volatility": 0.08},
    "wheat": {"price_per_quintal": 2275, "unit": "INR/quintal", "volatility": 0.06},
    "maize": {"price_per_quintal": 1962, "unit": "INR/quintal", "volatility": 0.10},
    "cotton": {"price_per_quintal": 6620, "unit": "INR/quintal", "volatility": 0.12},
    "soybean": {"price_per_quintal": 4600, "unit": "INR/quintal", "volatility": 0.09},
    "sugarcane": {"price_per_tonne": 315, "unit": "INR/tonne", "volatility": 0.05},
    "potato": {"price_per_quintal": 1200, "unit": "INR/quintal", "volatility": 0.15},
    "onion": {"price_per_quintal": 1800, "unit": "INR/quintal", "volatility": 0.20},
    "tomato": {"price_per_quintal": 2500, "unit": "INR/quintal", "volatility": 0.25},
    "mustard": {"price_per_quintal": 5650, "unit": "INR/quintal", "volatility": 0.07},
}

MARKETS_BY_REGION: dict[str, list[dict[str, Any]]] = {
    "punjab": [
        {"name": "Ludhiana Mandi", "lat": 30.90, "lon": 75.85, "type": "APMC"},
        {"name": "Amritsar Grain Market", "lat": 31.63, "lon": 74.87, "type": "APMC"},
        {"name": "Jalandhar Mandi", "lat": 31.32, "lon": 75.57, "type": "APMC"},
    ],
    "haryana": [
        {"name": "Karnal Mandi", "lat": 29.68, "lon": 76.98, "type": "APMC"},
        {"name": "Hisar Grain Market", "lat": 29.15, "lon": 75.72, "type": "APMC"},
    ],
    "uttar_pradesh": [
        {"name": "Lucknow Mandi", "lat": 26.85, "lon": 80.95, "type": "APMC"},
        {"name": "Agra Grain Market", "lat": 27.18, "lon": 78.02, "type": "APMC"},
    ],
    "maharashtra": [
        {"name": "Pune APMC", "lat": 18.52, "lon": 73.85, "type": "APMC"},
        {"name": "Nashik Mandi", "lat": 20.00, "lon": 73.78, "type": "APMC"},
    ],
}


def _simulate_price(base_price: float, volatility: float, crop: str) -> float:
    day_of_year = datetime.now().timetuple().tm_yday
    seasonal = math.sin(2 * math.pi * day_of_year / 365) * volatility * base_price
    return round(base_price + seasonal, 2)


def _get_trend(crop: str) -> str:
    day_of_year = datetime.now().timetuple().tm_yday
    slope = math.cos(2 * math.pi * day_of_year / 365)
    if slope > 0.3:
        return "rising"
    elif slope < -0.3:
        return "falling"
    return "stable"


def _find_region(lat: float, lon: float) -> str:
    if 29.5 <= lat <= 32.5 and 74.0 <= lon <= 77.0:
        return "punjab"
    elif 28.0 <= lat <= 30.5 and 74.5 <= lon <= 77.5:
        return "haryana"
    elif 24.0 <= lat <= 28.5 and 77.0 <= lon <= 84.5:
        return "uttar_pradesh"
    elif 16.0 <= lat <= 22.0 and 72.0 <= lon <= 80.5:
        return "maharashtra"
    return "punjab"


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_crop_price",
            description="Get current market price for a crop in a specific region",
            inputSchema={
                "type": "object",
                "properties": {
                    "crop": {
                        "type": "string",
                        "description": "Crop name (e.g., rice, wheat, maize, cotton)",
                    },
                    "region": {
                        "type": "string",
                        "description": "Region name (e.g., punjab, haryana, uttar_pradesh, maharashtra)",
                    },
                },
                "required": ["crop", "region"],
            },
        ),
        Tool(
            name="get_price_forecast",
            description="Get price trend forecast to help decide optimal selling time",
            inputSchema={
                "type": "object",
                "properties": {
                    "crop": {"type": "string", "description": "Crop name"},
                    "region": {"type": "string", "description": "Region name"},
                    "horizon_days": {
                        "type": "integer",
                        "description": "Forecast horizon in days (7-90)",
                        "minimum": 7,
                        "maximum": 90,
                    },
                },
                "required": ["crop", "region"],
            },
        ),
        Tool(
            name="get_nearby_markets",
            description="Find nearest agricultural markets (mandis) and their current buying prices",
            inputSchema={
                "type": "object",
                "properties": {
                    "latitude": {"type": "number", "description": "Farm latitude"},
                    "longitude": {"type": "number", "description": "Farm longitude"},
                    "crop": {"type": "string", "description": "Crop to check prices for"},
                },
                "required": ["latitude", "longitude", "crop"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    try:
        if name == "get_crop_price":
            return _handle_crop_price(arguments)
        elif name == "get_price_forecast":
            return _handle_price_forecast(arguments)
        elif name == "get_nearby_markets":
            return _handle_nearby_markets(arguments)
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Market data error: {str(e)}")]


def _handle_crop_price(args: dict[str, Any]) -> list[TextContent]:
    crop = args["crop"].lower().strip()
    region = args["region"].lower().strip().replace(" ", "_")

    if crop not in CROP_BASE_PRICES:
        available = ", ".join(CROP_BASE_PRICES.keys())
        return [TextContent(type="text", text=f"Crop '{crop}' not found. Available: {available}")]

    base = CROP_BASE_PRICES[crop]
    price_key = "price_per_quintal" if "price_per_quintal" in base else "price_per_tonne"
    current_price = _simulate_price(base[price_key], base["volatility"], crop)

    result = {
        "crop": crop,
        "region": region,
        "current_price": current_price,
        "unit": base["unit"],
        "trend": _get_trend(crop),
        "last_updated": datetime.now().isoformat(),
        "msp_reference": base[price_key],
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


def _handle_price_forecast(args: dict[str, Any]) -> list[TextContent]:
    crop = args["crop"].lower().strip()
    horizon = args.get("horizon_days", 30)

    if crop not in CROP_BASE_PRICES:
        return [TextContent(type="text", text=f"Crop '{crop}' not available for forecasting")]

    base = CROP_BASE_PRICES[crop]
    price_key = "price_per_quintal" if "price_per_quintal" in base else "price_per_tonne"
    base_price = base[price_key]
    volatility = base["volatility"]

    forecasts = []
    for day_offset in range(0, horizon, 7):
        future_day = datetime.now().timetuple().tm_yday + day_offset
        seasonal = math.sin(2 * math.pi * future_day / 365) * volatility * base_price
        forecasts.append({
            "date": (datetime.now() + timedelta(days=day_offset)).strftime("%Y-%m-%d"),
            "predicted_price": round(base_price + seasonal, 2),
        })

    trend = _get_trend(crop)
    if trend == "rising":
        recommendation = "Consider holding stock — prices trending upward"
    elif trend == "falling":
        recommendation = "Consider selling soon — prices trending downward"
    else:
        recommendation = "Prices stable — sell based on storage costs and cash needs"

    result = {
        "crop": crop,
        "region": args.get("region", "national"),
        "horizon_days": horizon,
        "weekly_forecast": forecasts,
        "overall_trend": trend,
        "recommendation": recommendation,
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


def _handle_nearby_markets(args: dict[str, Any]) -> list[TextContent]:
    lat, lon = args["latitude"], args["longitude"]
    crop = args["crop"].lower().strip()
    region = _find_region(lat, lon)

    markets = MARKETS_BY_REGION.get(region, MARKETS_BY_REGION["punjab"])

    if crop not in CROP_BASE_PRICES:
        return [TextContent(type="text", text=f"Crop '{crop}' not found in price database")]

    base = CROP_BASE_PRICES[crop]
    price_key = "price_per_quintal" if "price_per_quintal" in base else "price_per_tonne"

    market_results = []
    for market in markets:
        distance = math.sqrt((lat - market["lat"]) ** 2 + (lon - market["lon"]) ** 2) * 111
        price_variation = 1 + (hash(market["name"]) % 10 - 5) / 100
        market_results.append({
            "name": market["name"],
            "distance_km": round(distance, 1),
            "type": market["type"],
            "buying_price": round(base[price_key] * price_variation, 2),
            "unit": base["unit"],
        })

    market_results.sort(key=lambda m: m["distance_km"])

    result = {
        "crop": crop,
        "farmer_location": {"latitude": lat, "longitude": lon},
        "nearby_markets": market_results,
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
