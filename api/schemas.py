from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import date

class TravelRequest(BaseModel):
    destination: str = Field(
        ...,
        min_length=2,
        description="Destination city or country"
    )

    budget: float = Field(
        ...,
        gt=0,
        description="Total travel budget in PKR"
    )

    days: int = Field(
        ...,
        ge=1,
        le=30,
        description="Duration of the trip"
    )

    start_date: date = Field(
        ...,
        description="Trip start date"
    )

    end_date: date = Field(
        ...,
        description="Trip end date"
    )

    travel_style: str = Field(
        ...,
        description="Preferred travel style"
    )

    additional_requirements: Optional[str] = None

    @model_validator(mode="after")
    def validate_travel_dates(self):
        if self.end_date < self.start_date:
            raise ValueError(
                "End date cannot be earlier than start date."
            )

        calculated_days = (
            self.end_date - self.start_date
        ).days + 1

        if self.days != calculated_days:
            raise ValueError(
                f"Trip duration must be {calculated_days} days "
                "based on the selected dates."
            )

        return self

class PlaceResult(BaseModel):
    title: str
    description: str
    url: str

class ItineraryActivity(BaseModel):
    time: str = Field(
        ...,
        description="Morning, afternoon, or evening"
    )
    activity: str
    location: str
    description: str

class ItineraryDay(BaseModel):
    day: int = Field(..., ge=1)
    date: date
    activities: list[ItineraryActivity] = Field(
        default_factory=list
    )
    food_recommendations: list[str] = Field(
        default_factory=list
    )
    transportation: str = ""
    travel_tips: list[str] = Field(
        default_factory=list
    )

class StructuredItinerary(BaseModel):
    destination: str
    days: list[ItineraryDay] = Field(
        default_factory=list
    )

class TravelResponse(BaseModel):
    destination: str
    budget: float
    days: int
    budget_breakdown: str
    itinerary: str
    structured_itinerary: StructuredItinerary
    weather_information: str
    weather: dict = Field(default_factory=dict)
    places: list[PlaceResult] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)