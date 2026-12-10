from mcp.server.fastmcp import FastMCP
import httpx
import unicodedata

mcp = FastMCP("Wanderly Weather Server")

def normalize_location(value: str) -> str:
    """Normalize names for reliable text comparison."""
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    return value.strip().casefold()

@mcp.tool()
async def get_weather(latitude: float, longitude: float) -> dict:
    """Get current weather and a forecast of up to 16 days."""

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,relative_humidity_2m,"
            "precipitation,weather_code,wind_speed_10m"
        ),
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_probability_max"
        ),
        "forecast_days": 16,
        "timezone": "auto"
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def get_coordinates(city: str) -> dict:
    """Find a destination using Open-Meteo geocoding."""

    url = "https://geocoding-api.open-meteo.com/v1/search"

    search_text = city.strip()

    if not search_text:
        raise ValueError("Please enter a destination.")

    if "," in search_text:
        city_name, country_hint = [
            part.strip() for part in search_text.split(",", 1)
        ]
    else:
        city_name = search_text
        country_hint = ""

    params = {
        "name": city_name,
        "count": 10,
        "language": "en",
        "format": "json"
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    results = data.get("results", [])

    if not results:
        raise ValueError(
            f"No location found for '{city_name}'. "
            "Please check the spelling."
        )

    if country_hint:
        matching = [
            item for item in results
            if (
                normalize_location(item.get("country", ""))
                == normalize_location(country_hint)
                or normalize_location(item.get("country_code", ""))
                == normalize_location(country_hint)
            )
        ]

        if not matching:
            raise ValueError(
                f"No matching location found in {country_hint}."
            )

        candidates = matching

    else:
        candidates = results

    exact_matches = [
        item for item in candidates
        if normalize_location(item.get("name", ""))
        == normalize_location(city_name)
    ]

    if exact_matches:
        candidates = exact_matches

    # If the user didn't specify a country, prefer Pakistan
    # only when a matching Pakistani result exists.
    if not country_hint:
        pakistan_matches = [
            item for item in candidates
            if item.get("country_code") == "PK"
        ]

        if pakistan_matches:
            candidates = pakistan_matches

    if len(candidates) != 1:
        suggestions = [
            f"{item.get('name')}, {item.get('country')}"
            for item in candidates[:5]
        ]

        raise ValueError(
            f"Multiple locations match '{city_name}': "
            f"{'; '.join(suggestions)}. "
            "Please include the country."
        )

    location = candidates[0]

    return {
        "name": location.get("name"),
        "country": location.get("country"),
        "latitude": location.get("latitude"),
        "longitude": location.get("longitude")
    }
if __name__ == "__main__":
    mcp.run(transport="stdio")