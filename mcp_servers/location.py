"""Location resolver — converts place names to coordinates for MCP tools."""

KNOWN_LOCATIONS: dict[str, dict[str, float]] = {
    "ludhiana": {"latitude": 30.90, "longitude": 75.86},
    "amritsar": {"latitude": 31.63, "longitude": 74.87},
    "jalandhar": {"latitude": 31.33, "longitude": 75.57},
    "patiala": {"latitude": 30.34, "longitude": 76.39},
    "bathinda": {"latitude": 30.21, "longitude": 74.95},
    "chandigarh": {"latitude": 30.73, "longitude": 76.77},
    "karnal": {"latitude": 29.69, "longitude": 76.98},
    "hisar": {"latitude": 29.15, "longitude": 75.72},
    "rohtak": {"latitude": 28.89, "longitude": 76.59},
    "lucknow": {"latitude": 26.85, "longitude": 80.95},
    "agra": {"latitude": 27.18, "longitude": 78.02},
    "varanasi": {"latitude": 25.32, "longitude": 83.01},
    "kanpur": {"latitude": 26.45, "longitude": 80.35},
    "allahabad": {"latitude": 25.43, "longitude": 81.85},
    "pune": {"latitude": 18.52, "longitude": 73.86},
    "nashik": {"latitude": 20.00, "longitude": 73.78},
    "nagpur": {"latitude": 21.15, "longitude": 79.09},
    "aurangabad": {"latitude": 19.88, "longitude": 75.32},
    "bangalore": {"latitude": 12.97, "longitude": 77.59},
    "mysore": {"latitude": 12.30, "longitude": 76.66},
    "hubli": {"latitude": 15.36, "longitude": 75.12},
    "chennai": {"latitude": 13.08, "longitude": 80.27},
    "coimbatore": {"latitude": 11.00, "longitude": 76.96},
    "madurai": {"latitude": 9.93, "longitude": 78.12},
    "hyderabad": {"latitude": 17.39, "longitude": 78.49},
    "vijayawada": {"latitude": 16.51, "longitude": 80.65},
    "kolkata": {"latitude": 22.57, "longitude": 88.36},
    "bhubaneswar": {"latitude": 20.30, "longitude": 85.82},
    "patna": {"latitude": 25.61, "longitude": 85.14},
    "jaipur": {"latitude": 26.92, "longitude": 75.79},
    "jodhpur": {"latitude": 26.24, "longitude": 73.02},
    "indore": {"latitude": 22.72, "longitude": 75.86},
    "bhopal": {"latitude": 23.26, "longitude": 77.41},
    "ahmedabad": {"latitude": 23.02, "longitude": 72.57},
    "surat": {"latitude": 21.17, "longitude": 72.83},
    "rajkot": {"latitude": 22.30, "longitude": 70.78},
    # Districts/regions
    "punjab": {"latitude": 30.90, "longitude": 75.86},
    "haryana": {"latitude": 29.05, "longitude": 76.09},
    "uttar pradesh": {"latitude": 26.85, "longitude": 80.91},
    "maharashtra": {"latitude": 19.75, "longitude": 75.71},
    "karnataka": {"latitude": 15.32, "longitude": 75.71},
    "tamil nadu": {"latitude": 11.13, "longitude": 78.66},
    "telangana": {"latitude": 17.12, "longitude": 79.02},
    "west bengal": {"latitude": 22.99, "longitude": 87.85},
    "rajasthan": {"latitude": 27.02, "longitude": 74.22},
    "madhya pradesh": {"latitude": 22.97, "longitude": 78.66},
    "gujarat": {"latitude": 22.26, "longitude": 71.19},
    "bihar": {"latitude": 25.10, "longitude": 85.31},
    "odisha": {"latitude": 20.94, "longitude": 84.80},
}


def resolve_location(place_name: str) -> dict:
    """Convert a place name (city/district/state) to latitude and longitude.

    Use this when a farmer mentions a location by name instead of coordinates.
    """
    name = place_name.lower().strip()

    if name in KNOWN_LOCATIONS:
        loc = KNOWN_LOCATIONS[name]
        return {
            "status": "success",
            "place": place_name,
            "latitude": loc["latitude"],
            "longitude": loc["longitude"],
        }

    for key, loc in KNOWN_LOCATIONS.items():
        if key in name or name in key:
            return {
                "status": "success",
                "place": place_name,
                "matched": key,
                "latitude": loc["latitude"],
                "longitude": loc["longitude"],
            }

    return {
        "status": "not_found",
        "place": place_name,
        "message": f"Location '{place_name}' not in database. Please provide latitude and longitude, or try a nearby major city.",
    }
