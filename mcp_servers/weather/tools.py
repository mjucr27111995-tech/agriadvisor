"""Weather data tool bridge — calls Open-Meteo API or returns fallback data."""

from typing import Any

import httpx


OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


async def get_forecast_data(
    latitude: float, longitude: float, days: int = 7
) -> dict[str, Any]:
    """Get weather forecast from Open-Meteo for agricultural planning.

    Returns daily temperature, precipitation, wind, and humidity forecast.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max,relative_humidity_2m_mean",
        "forecast_days": min(days, 16),
        "timezone": "Asia/Kolkata",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(OPEN_METEO_FORECAST_URL, params=params)
            response.raise_for_status()
            data = response.json()

        daily = data.get("daily", {})
        forecasts = []
        dates = daily.get("time", [])

        for i, date in enumerate(dates):
            forecasts.append({
                "date": date,
                "temp_max_c": daily.get("temperature_2m_max", [None])[i],
                "temp_min_c": daily.get("temperature_2m_min", [None])[i],
                "precipitation_mm": daily.get("precipitation_sum", [None])[i],
                "wind_max_kmh": daily.get("windspeed_10m_max", [None])[i],
                "humidity_pct": daily.get("relative_humidity_2m_mean", [None])[i],
            })

        return {
            "status": "success",
            "location": {"latitude": latitude, "longitude": longitude},
            "forecast_days": len(forecasts),
            "forecasts": forecasts,
        }

    except httpx.HTTPStatusError as e:
        return {
            "status": "error",
            "error_code": "WTH-EXT-001",
            "message": f"Weather API returned {e.response.status_code}",
        }
    except httpx.TimeoutException:
        return {
            "status": "error",
            "error_code": "WTH-EXT-002",
            "message": "Weather API request timed out",
        }
    except Exception as e:
        return {
            "status": "error",
            "error_code": "WTH-INT-001",
            "message": f"Unexpected error fetching weather: {str(e)}",
        }


async def get_current_weather(
    latitude: float, longitude: float
) -> dict[str, Any]:
    """Get current weather conditions for a location.

    Returns temperature, humidity, wind speed, and weather description.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,windspeed_10m,weathercode",
        "timezone": "Asia/Kolkata",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(OPEN_METEO_FORECAST_URL, params=params)
            response.raise_for_status()
            data = response.json()

        current = data.get("current", {})
        weather_codes = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            51: "Light drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            80: "Rain showers",
            95: "Thunderstorm",
        }

        return {
            "status": "success",
            "location": {"latitude": latitude, "longitude": longitude},
            "current": {
                "temperature_c": current.get("temperature_2m"),
                "humidity_pct": current.get("relative_humidity_2m"),
                "wind_kmh": current.get("windspeed_10m"),
                "condition": weather_codes.get(
                    current.get("weathercode", 0), "Unknown"
                ),
            },
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "WTH-INT-002",
            "message": f"Failed to get current weather: {str(e)}",
        }
