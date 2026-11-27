"""
MCP Server: Weather + Currency Tools

Exposes two tools over MCP:
  - get_weather(city)
  - convert_currency(amount, from_currency, to_currency)

Both use free, no-API-key APIs:
  - Open-Meteo for geocoding + weather
  - Frankfurter.app for currency exchange rates

Uses the standalone `fastmcp` package (the same project that the official
MCP SDK's mcp.server.fastmcp module was originally built from) — matches
your installed dependency (fastmcp>=3.2.4).

Run standalone for a quick sanity check:
  uv run server/weather_currency_server.py
(it will just sit there waiting for an MCP client to connect over stdio)
"""

import httpx
from fastmcp import FastMCP

mcp = FastMCP("weather-currency-server")


@mcp.tool()
async def get_weather(city: str) -> str:
    """Get the current weather for a given city.

    Args:
        city: Name of the city, e.g. 'Stuttgart' or 'New York'
    """
    async with httpx.AsyncClient(timeout=10.0) as client:
        # Step 1: turn the city name into coordinates
        geo_resp = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
        )
        geo_data = geo_resp.json()

        if not geo_data.get("results"):
            return f"Could not find a location called '{city}'."

        loc = geo_data["results"][0]
        lat, lon = loc["latitude"], loc["longitude"]
        resolved_name = f"{loc['name']}, {loc.get('country', '')}".strip(", ")

        # Step 2: fetch current weather for those coordinates
        weather_resp = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": lat, "longitude": lon, "current_weather": True},
        )
        weather_data = weather_resp.json()
        current = weather_data.get("current_weather")

        if not current:
            return f"Could not fetch weather for {resolved_name}."

        temp = current.get("temperature")
        wind = current.get("windspeed")

        return f"Weather in {resolved_name}: {temp}°C, wind {wind} km/h."


@mcp.tool()
async def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert an amount of money from one currency to another using live rates.

    Args:
        amount: The amount of money to convert
        from_currency: 3-letter currency code to convert FROM, e.g. 'USD'
        to_currency: 3-letter currency code to convert TO, e.g. 'EUR'
    """
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        resp = await client.get(
            "https://api.frankfurter.dev/v1/latest",
            params={
                "amount": amount,
                "from": from_currency.upper(),
                "to": to_currency.upper(),
            },
        )
        if resp.status_code != 200:
            return f"Currency API error (status {resp.status_code}). Check the currency codes."
        data = resp.json()
        rates = data.get("rates", {})
        converted = rates.get(to_currency.upper())

        if converted is None:
            return f"Could not convert {from_currency.upper()} to {to_currency.upper()}."

        return f"{amount} {from_currency.upper()} = {converted} {to_currency.upper()}"


if __name__ == "__main__":
    # stdio transport: the client will launch this script as a subprocess
    # and talk to it over stdin/stdout using the MCP protocol.
    mcp.run(transport="stdio")