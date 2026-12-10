from datetime import date, timedelta
from pipeline.agents import budget_agent, writer_agent
from pipeline.mcp_client import get_weather, search_places

def filter_weather_for_trip(weather_data: dict, start_date: date, days: int):
    """Keep only forecast dates that overlap with the requested trip."""

    daily_forecast = weather_data.get("daily", {})
    forecast_dates = daily_forecast.get("time", [])

    trip_dates = [
        (start_date + timedelta(days=day)).isoformat()
        for day in range(days)
    ]

    matching_indices = [
        index
        for index, forecast_date in enumerate(forecast_dates)
        if forecast_date in trip_dates
    ]

    matching_dates = [
        forecast_dates[index]
        for index in matching_indices
    ]

    filtered_daily = {}

    for field, values in daily_forecast.items():
        if isinstance(values, list) and len(values) == len(forecast_dates):
            filtered_daily[field] = [
                values[index] for index in matching_indices
            ]

    weather_for_trip = {
        "current": weather_data.get("current", {}),
        "daily": filtered_daily
    }

    if len(matching_dates) == len(trip_dates):
        weather_notice = (
            "Weather forecast is available for all selected trip dates."
        )
    elif matching_dates:
        weather_notice = (
            f"Weather forecast is available only for these trip dates: "
            f"{', '.join(matching_dates)}. "
            "No forecast is available for the remaining trip dates. "
            "Do not assume or invent weather for those dates."
        )
    else:
        weather_notice = (
            "No weather forecast is available for the selected trip dates. "
            "Current weather is not a forecast for those dates. "
            "Do not invent weather information."
        )

    weather_information = weather_notice + "\n" + str(weather_for_trip)
    return weather_for_trip, weather_information

def create_travel_plan(
    destination: str,
    budget: float,
    days: int,
    start_date: date,
    end_date: date,
    travel_style: str,
    additional_requirements: str = ""
):
    # First agent: Generate budget analysis
    budget_result = budget_agent(
        destination=destination,
        budget=budget,
        days=days,
        travel_style=travel_style,
        additional_requirements=additional_requirements
    )

    warnings = []

    # Retrieve destination weather through MCP
    weather_for_trip = {}

    try:
        weather_result = get_weather(destination)

        weather_for_trip, weather_information = filter_weather_for_trip(
            weather_data=weather_result["weather"],
            start_date=start_date,
            days=days
        )

    except Exception as e:
        weather_information = (
            "Weather information is currently unavailable. "
            "Do not invent weather conditions."
        )
        warnings.append(f"Weather service unavailable: {str(e)}")

    # Search destination attractions through Search MCP
    places_result = []

    try:
        places_result = search_places(
            destination=destination,
            category="tourist attractions"
        )

        places_information = str(places_result)

    except Exception as e:
        places_information = (
            "Search results are currently unavailable. "
            "Do not invent details about specific attractions."
        )
        warnings.append(f"Search service unavailable: {str(e)}")

    # Second agent: Generate itinerary
    itinerary_result = writer_agent(
        destination=destination,
        days=days,
        start_date=start_date,
        end_date=end_date,
        travel_style=travel_style,
        budget_information=budget_result,
        weather_information=weather_information,
        places_information=places_information,
        additional_requirements=additional_requirements
    )

    return {
        "budget_breakdown": budget_result,
        "itinerary": itinerary_result,
        "weather_information": weather_information,
        "weather": weather_for_trip,
        "places": places_result,
        "warnings": warnings
    }