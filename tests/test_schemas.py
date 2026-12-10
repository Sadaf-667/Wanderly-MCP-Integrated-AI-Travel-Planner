from pydantic import ValidationError
from api.schemas import (TravelRequest, StructuredItinerary, ItineraryDay, ItineraryActivity)

def test_valid_travel_request():
    request = TravelRequest(
        destination="Paris",
        budget=200000,
        days=3,
        start_date="2027-06-10",
        end_date="2027-06-12",
        travel_style="Balanced"
    )

    assert request.destination == "Paris"
    assert request.budget == 200000
    assert request.days == 3
    assert str(request.start_date) == "2027-06-10"

def test_invalid_budget():
    try:
        TravelRequest(
            destination="Paris",
            budget=-100,
            days=3,
            start_date="2027-06-10",
            end_date="2027-06-12",
            travel_style="Balanced"
        )
        assert False, "Negative budget should not be accepted"

    except ValidationError:
        assert True

def test_invalid_trip_duration():
    try:
        TravelRequest(
            destination="Paris",
            budget=200000,
            days=45,
            start_date="2027-06-10",
            end_date="2027-06-12",
            travel_style="Balanced"
        )
        assert False, "Trips longer than 30 days should not be accepted"

    except ValidationError:
        assert True

def test_invalid_travel_dates():
    try:
        TravelRequest(
            destination="Paris",
            budget=200000,
            days=3,
            start_date="2027-06-12",
            end_date="2027-06-10",
            travel_style="Balanced"
        )
        assert False, "End date before start date should not be accepted"

    except ValidationError:
        assert True

def test_valid_travel_dates():
    request = TravelRequest(
        destination="Paris",
        budget=200000,
        days=3,
        start_date="2027-06-10",
        end_date="2027-06-12",
        travel_style="Balanced"
    )

    assert request.start_date < request.end_date

def test_invalid_days_date_mismatch():
    try:
        TravelRequest(
            destination="Paris",
            budget=200000,
            days=5,
            start_date="2027-06-10",
            end_date="2027-06-12",
            travel_style="Balanced"
        )
        assert False, "Days should match the selected date range"

    except ValidationError:
        assert True

def test_structured_itinerary_validation():
    itinerary = StructuredItinerary(
        destination="Paris",
        days=[
            ItineraryDay(
                day=1,
                date="2027-06-10",
                activities=[
                    ItineraryActivity(
                        time="Morning",
                        activity="Visit Eiffel Tower",
                        location="Paris",
                        description="Explore the famous landmark."
                    )
                ],
                food_recommendations=["French breakfast"],
                transportation="Metro",
                travel_tips=["Book tickets in advance."]
            )
        ]
    )

    assert itinerary.destination == "Paris"
    assert len(itinerary.days) == 1
    assert itinerary.days[0].day == 1
    assert itinerary.days[0].activities[0].time == "Morning"