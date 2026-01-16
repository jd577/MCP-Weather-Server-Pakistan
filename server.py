from typing import Any
import httpx
import os
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("weather")

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"


async def make_request(url: str, params: dict) -> dict[str, Any] | None:
    """Make API request with error handling"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=15.0)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"⚠️ Error: {e}")
            return None


@mcp.tool()
async def get_weather(city: str, units: str = "metric") -> str:
    """Get current weather by city name"""
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": units
    }

    url = f"{OPENWEATHER_BASE_URL}/weather"
    data = await make_request(url, params)

    if not data or "main" not in data:
        return f"❌ Could not fetch weather for '{city}'."

    desc = data["weather"][0]["description"].capitalize()
    temp = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]

    return f"🌤️ Weather in {city}:\n- {desc}\n- Temperature: {temp}°C (feels like {feels_like}°C)\n- Humidity: {humidity}%"


@mcp.tool()
async def get_forecast(city: str, units: str = "metric") -> str:
    """Get 5-day forecast by city"""
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": units
    }

    url = f"{OPENWEATHER_BASE_URL}/forecast"
    data = await make_request(url, params)

    if not data or "list" not in data:
        return f"❌ Could not fetch forecast for '{city}'."

    forecast = []
    for entry in data["list"][:5]:  # next 5 intervals
        dt_txt = entry["dt_txt"]
        temp = entry["main"]["temp"]
        desc = entry["weather"][0]["description"].capitalize()
        forecast.append(f"{dt_txt}: {temp}°C — {desc}")

    return f"📅 5-Day Forecast for {city}:\n" + "\n".join(forecast)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
