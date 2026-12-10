import re
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from api.schemas import (TravelRequest, TravelResponse, StructuredItinerary)
from pipeline.orchestrator import create_travel_plan
from pipeline.calendar_generator import generate_ics

app = FastAPI(
    title="Wanderly API",
    description="AI-powered travel planning backend",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to Wanderly API!",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/plan", response_model=TravelResponse)
def create_plan(request: TravelRequest):
    try:
        results = create_travel_plan(
            destination=request.destination,
            budget=request.budget,
            days=request.days,
            start_date=request.start_date,
            end_date=request.end_date,
            travel_style=request.travel_style,
            additional_requirements=request.additional_requirements or ""
        )

        structured_itinerary = StructuredItinerary.model_validate_json(
            results["itinerary"]
        )

        return TravelResponse(
            destination=request.destination,
            budget=request.budget,
            days=request.days,
            budget_breakdown=results["budget_breakdown"],
            itinerary=results["itinerary"],
            structured_itinerary=structured_itinerary,
            weather_information=results["weather_information"],
            weather=results["weather"],
            places=results["places"],
            warnings=results["warnings"]
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Travel plan generation failed: {str(e)}"
        )

@app.post("/calendar")
def download_calendar(itinerary: StructuredItinerary):

    try:
        calendar_data = generate_ics(itinerary)

        safe_destination = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            itinerary.destination
        )

        filename = f"wanderly_{safe_destination}.ics"

        return Response(
            content=calendar_data,
            media_type="text/calendar",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{filename}"'
                )
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Calendar generation failed: {str(e)}"
        )