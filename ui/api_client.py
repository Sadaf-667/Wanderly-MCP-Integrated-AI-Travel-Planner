import os
import httpx

API_BASE_URL = os.getenv(
    "WANDERLY_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

def generate_travel_plan(
    destination: str,
    budget: float,
    days: int,
    start_date: str,
    end_date: str,
    travel_style: str,
    travelers: int,
    interests: list[str],
    additional_requirements: str
) -> dict:
    """Send the user's travel details to the FastAPI backend."""

    requirements = [f"Number of travelers: {travelers}"]

    if interests:
        requirements.append(
            "User interests: " + ", ".join(interests)
        )

    if additional_requirements.strip():
        requirements.append(
            "Additional preferences: "
            + additional_requirements.strip()
        )

    payload = {
        "destination": destination,
        "budget": budget,
        "days": days,
        "start_date": start_date,
        "end_date": end_date,
        "travel_style": travel_style,
        "additional_requirements": "\n".join(requirements)
    }

    try:
        response = httpx.post(
            f"{API_BASE_URL}/plan",
            json=payload,
            timeout=180.0
        )

        response.raise_for_status()
        return response.json()

    except httpx.HTTPStatusError as error:
        try:
            detail = error.response.json().get(
                "detail",
                error.response.text
            )
        except ValueError:
            detail = error.response.text

        raise RuntimeError(
            f"Travel planning failed: {detail}"
        ) from error

    except httpx.RequestError as error:
        raise RuntimeError(
            "Could not connect to the Wanderly API. "
            "Please make sure the FastAPI server is running."
        ) from error

def download_calendar(itinerary: dict) -> bytes:
    """Request an ICS calendar file for a structured itinerary."""

    try:
        response = httpx.post(
            f"{API_BASE_URL}/calendar",
            json=itinerary,
            timeout=30.0
        )

        response.raise_for_status()
        return response.content

    except httpx.HTTPStatusError as error:
        try:
            detail = error.response.json().get(
                "detail",
                error.response.text
            )
        except ValueError:
            detail = error.response.text

        raise RuntimeError(
            f"Calendar generation failed: {detail}"
        ) from error

    except httpx.RequestError as error:
        raise RuntimeError(
            "Could not connect to the Wanderly API to generate "
            "the calendar file."
        ) from error