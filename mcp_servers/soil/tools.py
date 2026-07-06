"""Soil data tool bridge — callable directly or via MCP server."""

from typing import Any


SOIL_DATABASE: dict[str, dict[str, Any]] = {
    "indo_gangetic_plain": {
        "type": "alluvial",
        "ph": 7.2,
        "organic_carbon_pct": 0.6,
        "nitrogen_kg_ha": 280,
        "phosphorus_kg_ha": 22,
        "potassium_kg_ha": 180,
        "texture": "loamy",
        "drainage": "well-drained",
        "suitable_crops": ["wheat", "rice", "sugarcane", "maize", "potato"],
    },
    "deccan_plateau": {
        "type": "black_cotton",
        "ph": 8.1,
        "organic_carbon_pct": 0.4,
        "nitrogen_kg_ha": 220,
        "phosphorus_kg_ha": 18,
        "potassium_kg_ha": 320,
        "texture": "clayey",
        "drainage": "poor",
        "suitable_crops": ["cotton", "soybean", "sorghum", "chickpea", "sunflower"],
    },
    "coastal": {
        "type": "laterite",
        "ph": 5.5,
        "organic_carbon_pct": 1.2,
        "nitrogen_kg_ha": 310,
        "phosphorus_kg_ha": 12,
        "potassium_kg_ha": 150,
        "texture": "sandy_loam",
        "drainage": "excessive",
        "suitable_crops": ["coconut", "rice", "cashew", "areca_nut", "rubber"],
    },
    "arid_western": {
        "type": "desert_sandy",
        "ph": 8.5,
        "organic_carbon_pct": 0.2,
        "nitrogen_kg_ha": 140,
        "phosphorus_kg_ha": 10,
        "potassium_kg_ha": 200,
        "texture": "sandy",
        "drainage": "excessive",
        "suitable_crops": ["bajra", "guar", "moth_bean", "mustard", "cumin"],
    },
}


def _classify_region(latitude: float, longitude: float) -> str:
    """Classify farm location into an agro-ecological region."""
    if latitude > 25.0 and 76.0 < longitude < 88.0:
        return "indo_gangetic_plain"
    if latitude < 20.0 and longitude > 76.0:
        return "coastal"
    if longitude < 73.0 and latitude < 28.0:
        return "arid_western"
    return "deccan_plateau"


def get_soil_data(latitude: float, longitude: float) -> dict[str, Any]:
    """Get soil characteristics for a farm location.

    Returns soil type, pH, nutrient levels, texture, and suitable crops.
    """
    try:
        region = _classify_region(latitude, longitude)
        soil = SOIL_DATABASE[region]
        return {
            "status": "success",
            "location": {"latitude": latitude, "longitude": longitude},
            "region": region,
            "soil": soil,
        }
    except Exception as e:
        return {
            "status": "error",
            "error_code": "SOIL-EXT-001",
            "message": f"Failed to retrieve soil data: {str(e)}",
        }
