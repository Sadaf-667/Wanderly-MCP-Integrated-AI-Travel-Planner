import asyncio
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def get_destination_weather(city: str):
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_servers/weather_server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            # Find destination coordinates
            location_result = await session.call_tool(
                "get_coordinates",
                arguments={"city": city}
            )

            if location_result.isError:
                raise RuntimeError("Could not find destination coordinates.")

            location = json.loads(
                location_result.content[0].text
            )

            # Retrieve destination weather
            weather_result = await session.call_tool(
                "get_weather",
                arguments={
                    "latitude": location["latitude"],
                    "longitude": location["longitude"]
                }
            )

            if weather_result.isError:
                raise RuntimeError("Could not retrieve destination weather.")

            weather = json.loads(
                weather_result.content[0].text
            )

            return {
                "location": location,
                "weather": weather
            }

def get_weather(city: str):
    return asyncio.run(get_destination_weather(city))


async def search_destination_places(
    destination: str,
    category: str = "tourist attractions"
):
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_servers/search_server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "search_places",
                arguments={
                    "destination": destination,
                    "category": category
                }
            )

            if result.isError:
                raise RuntimeError("Could not search destination places.")

            if not result.content:
                raise RuntimeError("Search returned no results.")

            places = [
                json.loads(item.text)
                for item in result.content
            ]

            return places


def search_places(
    destination: str,
    category: str = "tourist attractions"
):
    return asyncio.run(
        search_destination_places(destination, category)
    )