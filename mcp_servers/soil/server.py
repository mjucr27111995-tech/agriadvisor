"""Soil MCP Server — Provides soil profile and crop suitability data for Indian agricultural regions."""

import asyncio
import json
import math
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

server = Server("agriadvisor-soil")

SOIL_PROFILES: dict[str, dict[str, Any]] = {
    "punjab": {
        "region": "Punjab",
        "center_lat": 30.9,
        "center_lon": 75.8,
        "soil_type": "Sandy loam",
        "ph": 7.5,
        "organic_matter_percent": 0.65,
        "drainage": "good",
        "fertility_rating": "high",
        "nitrogen_kg_per_ha": 280,
        "phosphorus_kg_per_ha": 22,
        "potassium_kg_per_ha": 180,
    },
    "haryana": {
        "region": "Haryana",
        "center_lat": 29.0,
        "center_lon": 76.0,
        "soil_type": "Clay loam",
        "ph": 8.0,
        "organic_matter_percent": 0.45,
        "drainage": "moderate",
        "fertility_rating": "medium",
        "nitrogen_kg_per_ha": 220,
        "phosphorus_kg_per_ha": 18,
        "potassium_kg_per_ha": 150,
    },
    "uttar_pradesh": {
        "region": "Uttar Pradesh",
        "center_lat": 26.8,
        "center_lon": 80.9,
        "soil_type": "Alluvial",
        "ph": 7.2,
        "organic_matter_percent": 0.72,
        "drainage": "good",
        "fertility_rating": "high",
        "nitrogen_kg_per_ha": 300,
        "phosphorus_kg_per_ha": 25,
        "potassium_kg_per_ha": 200,
    },
    "maharashtra": {
        "region": "Maharashtra",
        "center_lat": 19.8,
        "center_lon": 75.3,
        "soil_type": "Black cotton (vertisol)",
        "ph": 7.8,
        "organic_matter_percent": 0.55,
        "drainage": "poor",
        "fertility_rating": "medium",
        "nitrogen_kg_per_ha": 240,
        "phosphorus_kg_per_ha": 15,
        "potassium_kg_per_ha": 320,
    },
    "karnataka": {
        "region": "Karnataka",
        "center_lat": 15.3,
        "center_lon": 75.7,
        "soil_type": "Red laterite",
        "ph": 6.0,
        "organic_matter_percent": 0.35,
        "drainage": "excessive",
        "fertility_rating": "low",
        "nitrogen_kg_per_ha": 150,
        "phosphorus_kg_per_ha": 10,
        "potassium_kg_per_ha": 120,
    },
}

CROP_SUITABILITY: dict[str, dict[str, Any]] = {
    "punjab": {
        "suitable_crops": ["wheat", "rice", "maize", "cotton", "sugarcane", "mustard"],
        "amendments_needed": ["zinc supplementation", "periodic gypsum for sodicity management"],
    },
    "haryana": {
        "suitable_crops": ["wheat", "rice", "mustard", "bajra", "cotton"],
        "amendments_needed": [
            "gypsum for alkalinity correction",
            "organic matter addition",
            "zinc and iron micronutrients",
        ],
    },
    "uttar_pradesh": {
        "suitable_crops": ["wheat", "rice", "sugarcane", "potato", "maize", "mustard"],
        "amendments_needed": ["balanced NPK fertilization", "green manuring for organic matter"],
    },
    "maharashtra": {
        "suitable_crops": ["cotton", "soybean", "sugarcane", "onion", "jowar"],
        "amendments_needed": [
            "improved drainage infrastructure",
            "lime application for pH balance",
            "phosphorus supplementation",
        ],
    },
    "karnataka": {
        "suitable_crops": ["ragi", "groundnut", "sunflower", "maize", "coffee"],
        "amendments_needed": [
            "heavy organic matter addition",
            "lime to raise pH",
            "phosphorus and potassium fertilizers",
            "mulching to reduce water loss",
        ],
    },
}


def _find_nearest_region(latitude: float, longitude: float) -> str:
    """Find the nearest known region based on Euclidean distance to region centers."""
    min_distance = float("inf")
    nearest_region = "punjab"

    for region_key, profile in SOIL_PROFILES.items():
        distance = math.sqrt(
            (latitude - profile["center_lat"]) ** 2
            + (longitude - profile["center_lon"]) ** 2
        )
        if distance < min_distance:
            min_distance = distance
            nearest_region = region_key

    return nearest_region


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_soil_profile",
            description="Get detailed soil profile data for agricultural planning at a specific location",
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
            name="get_crop_suitability",
            description="Get suitable crops and soil amendments needed for a location",
            inputSchema={
                "type": "object",
                "properties": {
                    "latitude": {"type": "number", "description": "Latitude of the farm location"},
                    "longitude": {"type": "number", "description": "Longitude of the farm location"},
                },
                "required": ["latitude", "longitude"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    try:
        if name == "get_soil_profile":
            return _handle_soil_profile(arguments)
        elif name == "get_crop_suitability":
            return _handle_crop_suitability(arguments)
        else:
            return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]
    except KeyError as e:
        return [TextContent(type="text", text=json.dumps({"error": f"Missing required field: {e}"}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": f"Soil data error: {str(e)}"}))]


def _handle_soil_profile(args: dict[str, Any]) -> list[TextContent]:
    latitude: float = args["latitude"]
    longitude: float = args["longitude"]
    region_key = _find_nearest_region(latitude, longitude)
    profile = SOIL_PROFILES[region_key]

    result = {
        "location": {"latitude": latitude, "longitude": longitude},
        "matched_region": profile["region"],
        "soil_type": profile["soil_type"],
        "ph": profile["ph"],
        "organic_matter_percent": profile["organic_matter_percent"],
        "drainage": profile["drainage"],
        "fertility_rating": profile["fertility_rating"],
        "nutrients": {
            "nitrogen_kg_per_ha": profile["nitrogen_kg_per_ha"],
            "phosphorus_kg_per_ha": profile["phosphorus_kg_per_ha"],
            "potassium_kg_per_ha": profile["potassium_kg_per_ha"],
        },
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


def _handle_crop_suitability(args: dict[str, Any]) -> list[TextContent]:
    latitude: float = args["latitude"]
    longitude: float = args["longitude"]
    region_key = _find_nearest_region(latitude, longitude)
    suitability = CROP_SUITABILITY[region_key]
    profile = SOIL_PROFILES[region_key]

    result = {
        "location": {"latitude": latitude, "longitude": longitude},
        "matched_region": profile["region"],
        "soil_type": profile["soil_type"],
        "suitable_crops": suitability["suitable_crops"],
        "amendments_needed": suitability["amendments_needed"],
    }
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
