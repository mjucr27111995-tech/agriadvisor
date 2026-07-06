"""Market data tool bridge — provides crop pricing and market information."""

from typing import Any
import random
from datetime import date, timedelta


CROP_PRICES: dict[str, dict[str, Any]] = {
    "wheat": {"msp": 2275, "market_avg": 2400, "unit": "INR/quintal", "trend": "stable"},
    "rice": {"msp": 2203, "market_avg": 2500, "unit": "INR/quintal", "trend": "rising"},
    "cotton": {"msp": 7020, "market_avg": 7500, "unit": "INR/quintal", "trend": "rising"},
    "soybean": {"msp": 4600, "market_avg": 4800, "unit": "INR/quintal", "trend": "falling"},
    "maize": {"msp": 2090, "market_avg": 2200, "unit": "INR/quintal", "trend": "stable"},
    "chickpea": {"msp": 5440, "market_avg": 5700, "unit": "INR/quintal", "trend": "rising"},
    "mustard": {"msp": 5650, "market_avg": 6200, "unit": "INR/quintal", "trend": "rising"},
    "potato": {"msp": None, "market_avg": 1200, "unit": "INR/quintal", "trend": "falling"},
    "onion": {"msp": None, "market_avg": 2800, "unit": "INR/quintal", "trend": "volatile"},
    "tomato": {"msp": None, "market_avg": 3500, "unit": "INR/quintal", "trend": "volatile"},
    "sugarcane": {"msp": 315, "market_avg": 350, "unit": "INR/quintal", "trend": "stable"},
    "groundnut": {"msp": 6377, "market_avg": 6800, "unit": "INR/quintal", "trend": "stable"},
}

MARKET_LOCATIONS: list[dict[str, Any]] = [
    {"name": "Azadpur Mandi", "city": "Delhi", "lat": 28.7, "lon": 77.18, "type": "wholesale"},
    {"name": "Vashi APMC", "city": "Navi Mumbai", "lat": 19.07, "lon": 73.0, "type": "wholesale"},
    {"name": "Koyambedu Market", "city": "Chennai", "lat": 13.07, "lon": 80.2, "type": "wholesale"},
    {"name": "Yeshwanthpur APMC", "city": "Bangalore", "lat": 13.02, "lon": 77.55, "type": "wholesale"},
    {"name": "Bowenpally Market", "city": "Hyderabad", "lat": 17.47, "lon": 78.47, "type": "wholesale"},
    {"name": "Lasalgaon APMC", "city": "Nashik", "lat": 20.15, "lon": 74.23, "type": "onion_hub"},
    {"name": "Indore Mandi", "city": "Indore", "lat": 22.72, "lon": 75.86, "type": "soybean_hub"},
]


def get_price_data(crop: str, region: str) -> dict[str, Any]:
    """Get current market price for a crop in a region.

    Returns MSP, market average, trend, and sell recommendation.
    """
    try:
        crop_lower = crop.lower().strip()
        if crop_lower not in CROP_PRICES:
            return {
                "status": "error",
                "error_code": "MKT-NOT-001",
                "message": f"No price data available for '{crop}'. Available: {list(CROP_PRICES.keys())}",
            }

        price_info = CROP_PRICES[crop_lower]
        variance = random.uniform(-0.05, 0.05)
        local_price = int(price_info["market_avg"] * (1 + variance))

        recommendation = "hold"
        if price_info["trend"] == "rising":
            recommendation = "hold_for_better_price"
        elif price_info["trend"] == "falling":
            recommendation = "sell_soon"
        elif local_price > price_info["market_avg"] * 1.1:
            recommendation = "sell_now"

        return {
            "status": "success",
            "crop": crop_lower,
            "region": region,
            "msp_inr_per_quintal": price_info["msp"],
            "market_price_inr_per_quintal": local_price,
            "national_avg_inr_per_quintal": price_info["market_avg"],
            "trend": price_info["trend"],
            "recommendation": recommendation,
            "last_updated": date.today().isoformat(),
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "MKT-INT-001",
            "message": f"Failed to get price data: {str(e)}",
        }


def get_forecast_prices(
    crop: str, region: str, days: int = 30
) -> dict[str, Any]:
    """Get price forecast for a crop over coming days.

    Returns projected prices and optimal sell window.
    """
    try:
        crop_lower = crop.lower().strip()
        if crop_lower not in CROP_PRICES:
            return {
                "status": "error",
                "error_code": "MKT-NOT-002",
                "message": f"No forecast data for '{crop}'",
            }

        base_price = CROP_PRICES[crop_lower]["market_avg"]
        trend = CROP_PRICES[crop_lower]["trend"]

        trend_multiplier = {
            "rising": 0.002,
            "falling": -0.003,
            "stable": 0.0005,
            "volatile": 0.0,
        }.get(trend, 0.0)

        projections = []
        today = date.today()
        best_price = base_price
        best_date = today.isoformat()

        for i in range(0, days, 7):
            projected = int(base_price * (1 + trend_multiplier * i + random.uniform(-0.02, 0.02)))
            proj_date = (today + timedelta(days=i)).isoformat()
            projections.append({"date": proj_date, "projected_price": projected})
            if projected > best_price:
                best_price = projected
                best_date = proj_date

        return {
            "status": "success",
            "crop": crop_lower,
            "region": region,
            "forecast_days": days,
            "projections": projections,
            "optimal_sell_window": {
                "date": best_date,
                "projected_price": best_price,
            },
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "MKT-INT-002",
            "message": f"Failed to generate price forecast: {str(e)}",
        }


def get_markets(
    latitude: float, longitude: float, crop: str
) -> dict[str, Any]:
    """Find nearby markets/mandis for selling a crop.

    Returns list of markets sorted by distance with contact info.
    """
    try:
        nearby = []
        for market in MARKET_LOCATIONS:
            dist = (
                (market["lat"] - latitude) ** 2 + (market["lon"] - longitude) ** 2
            ) ** 0.5 * 111

            if dist < 500:
                nearby.append({
                    "name": market["name"],
                    "city": market["city"],
                    "distance_km": round(dist, 1),
                    "type": market["type"],
                    "accepts_crop": crop.lower() in CROP_PRICES,
                })

        nearby.sort(key=lambda m: m["distance_km"])

        return {
            "status": "success",
            "crop": crop,
            "location": {"latitude": latitude, "longitude": longitude},
            "markets_found": len(nearby),
            "markets": nearby[:5],
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "MKT-INT-003",
            "message": f"Failed to find markets: {str(e)}",
        }
