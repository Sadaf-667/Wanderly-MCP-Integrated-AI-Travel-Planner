from datetime import date, datetime
from icalendar import Calendar
from api.schemas import (StructuredItinerary, ItineraryDay, ItineraryActivity)
from pipeline.calendar_generator import generate_ics

def test_generate_ics_calendar():
    itinerary = StructuredItinerary(
        destination="Paris",
        days=[
            ItineraryDay(
                day=1,
                date=date(2027, 6, 10),
                activities=[
                    ItineraryActivity(
                        time="Morning",
                        activity="Visit Eiffel Tower",
                        location="Eiffel Tower, Paris",
                        description="Explore the famous landmark."
                    ),
                    ItineraryActivity(
                        time="Afternoon",
                        activity="Visit Louvre Museum",
                        location="Louvre Museum, Paris",
                        description="Explore the art collections."
                    ),
                    ItineraryActivity(
                        time="Evening",
                        activity="Seine River Walk",
                        location="Seine River, Paris",
                        description="Enjoy a walk along the river."
                    )
                ]
            )
        ]
    )

    calendar_data = generate_ics(itinerary)

    assert isinstance(calendar_data, bytes)
    assert b"BEGIN:VCALENDAR" in calendar_data

    calendar = Calendar.from_ical(calendar_data)

    events = [
        component
        for component in calendar.walk()
        if component.name == "VEVENT"
    ]
    assert len(events) == 3

    event_titles = [
        str(event.get("summary"))
        for event in events
    ]
    assert "Visit Eiffel Tower" in event_titles
    assert "Visit Louvre Museum" in event_titles
    assert "Seine River Walk" in event_titles

def test_calendar_event_has_correct_date():
    itinerary = StructuredItinerary(
        destination="Paris",
        days=[
            ItineraryDay(
                day=1,
                date=date(2027, 6, 10),
                activities=[
                    ItineraryActivity(
                        time="Morning",
                        activity="Visit Eiffel Tower",
                        location="Paris",
                        description="Explore the landmark."
                    )
                ]
            )
        ]
    )

    calendar_data = generate_ics(itinerary)
    calendar = Calendar.from_ical(calendar_data)

    events = [
        component
        for component in calendar.walk()
        if component.name == "VEVENT"
    ]

    event_start = events[0].get("dtstart").dt

    assert event_start == datetime(2027, 6, 10, 9, 0)