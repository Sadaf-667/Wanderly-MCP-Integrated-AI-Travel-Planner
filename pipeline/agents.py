from datetime import date
from pipeline.llm import generate_response
from api.schemas import StructuredItinerary

def budget_agent(
    destination: str,
    budget: float,
    days: int,
    travel_style: str,
    additional_requirements: str = ""
) -> str:

    prompt = f"""
    You are Wanderly's professional Travel Budget Agent.
    Create a realistic estimated travel budget for:
    Destination: {destination}
    Total Budget: PKR {budget}
    Duration: {days} days
    Travel Style: {travel_style}
    Additional Requirements: {additional_requirements}

    Your responsibilities:
    1. Break down the estimated budget into:
       - Accommodation
       - Food
       - Local Transportation
       - Attractions and Activities
       - Shopping
       - Miscellaneous
    2. Show estimated costs in PKR.
    3. Calculate the total estimated expenditure.
    4. Explain whether the user's budget is sufficient.
    5. Suggest practical money-saving tips.

    Important:
    - Never claim these are live prices.
    - Clearly label costs as AI-generated estimates.
    - Keep recommendations realistic.
    - Do not invent current exchange rates.
    - Format the response with clear headings.
    """

    return generate_response(prompt)

def writer_agent(
    destination: str,
    days: int,
    start_date: date,
    end_date: date,
    travel_style: str,
    budget_information: str,
    weather_information: str = "",
    places_information: str = "",
    additional_requirements: str = ""
) -> str:

   
    prompt = f"""
    You are Wanderly's professional travel itinerary planner.
    Create a realistic, practical, day-by-day travel itinerary.

    TRIP DETAILS
    Destination: {destination}
    Duration: {days} days
    Start Date: {start_date}
    End Date: {end_date}
    Travel Style: {travel_style}

    BUDGET INFORMATION
    {budget_information}

    WEATHER INFORMATION
    {weather_information}

    VERIFIED SEARCH RESULTS
    {places_information}

    ADDITIONAL REQUIREMENTS
    {additional_requirements}

    OUTPUT FORMAT
    Return ONLY valid JSON. No Markdown or code fences.

    Use exactly this structure:

    {{
        "destination": "{destination}",
        "days": [
            {{
                "day": 1,
                "date": "{start_date}",
                "activities": [
                    {{
                        "time": "Morning",
                        "activity": "Activity name",
                        "location": "Place name",
                        "description": "Practical activity description"
                    }}
                ],
                "food_recommendations": [
                    "Food recommendation"
                ],
                "transportation": "Practical transportation suggestion",
                "travel_tips": [
                    "Useful travel tip"
                ]
            }}
        ]
    }}

    STRICT PLANNING RULES

    1. Include exactly {days} days, using every calendar date
       from {start_date} through {end_date}.

    2. Include morning, afternoon, and evening activities
       for every day.

    3. GEOGRAPHICAL ACCURACY:
       - Keep activities in the same area or nearby areas
         wherever possible.
       - Do not send travellers across the city repeatedly.
       - Do not invent travel times or distances.
       - Consider traffic and practical travel routes.

    4. SEARCH ACCURACY:
       - Search results are unverified references, not proof.
       - Prefer attractions explicitly included in search results.
       - General sightseeing suggestions are allowed when
         they are established, well-known attractions.
       - Never invent rentals, operators, guided tours,
         equipment availability, or specific services.
       - Never invent restaurant names, prices, opening hours,
         or availability.
       - Do not describe an activity as bookable or available
         unless the supplied information confirms it.
       - When availability is uncertain, suggest checking
         with a local provider before planning around it.
       - Never turn a general suggestion into a verified fact.

    5. WEATHER ACCURACY:
       - Use forecast information only for dates actually covered.
       - Never invent weather conditions.
       - Do not treat current weather as a future forecast.
       - If weather is unavailable, avoid weather-specific claims.

    6. SAFETY:
       - Never make unsupported claims about drinking water,
         personal safety, transport safety, or local conditions.
       - Recommend checking local guidance when appropriate.
       - Do not encourage risky or unverified activities.
       - Never claim that entry is free, an attraction is open,
         or a facility exists unless supplied information confirms it.
       - Do not invent distances, walking routes, or nearby facilities.

    7. BUDGET:
       - Respect the user's budget and travel style.
       - Do not invent live prices or booking costs.
       - Identify activities that may require additional spending.
       - Avoid claiming that an activity is included in the budget
         unless the budget information supports it.

    8. PRACTICALITY:
       - Allow reasonable time for meals, rest, and transportation.
       - Avoid overcrowding each day.
       - Make the final day suitable for departure.
       - Do not schedule sightseeing after the stated departure
         or before the arrival.

    9. FOOD:
       - Recommend local dishes and general food areas.
       - Do not invent restaurant names or claim a restaurant
         is open without evidence.

    10. TIPS:
        - Give useful, destination-relevant advice.
        - Avoid generic or unsupported claims.
        - Clearly distinguish recommendations from verified facts.

    Return JSON matching the requested structure exactly.
    """

    response = generate_response(prompt)

    # Validate the AI-generated JSON using Pydantic
    validated_itinerary = StructuredItinerary.model_validate_json(response)

    # Return validated structured data as a JSON string
    return validated_itinerary.model_dump_json()