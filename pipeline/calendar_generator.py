from datetime import datetime, time, timedelta
from icalendar import Calendar, Event
from api.schemas import StructuredItinerary

def generate_ics(itinerary: StructuredItinerary) -> bytes:
    """Convert a validated Wanderly itinerary into an ICS calendar file."""

    calendar = Calendar()
    calendar.add("prodid", "-//Wanderly Travel Planner//EN")
    calendar.add("version", "2.0")
    calendar.add("name", f"Wanderly Trip to {itinerary.destination}")

    activity_times = {
        "morning": time(9, 0),
        "afternoon": time(13, 0),
        "evening": time(18, 0)
    }

    for day in itinerary.days:
        for activity in day.activities:
            start_time = activity_times.get(
                activity.time.strip().lower(),
                time(9, 0)
            )
            start_datetime = datetime.combine(
                day.date,
                start_time
            )
            end_datetime = start_datetime + timedelta(hours=2)

            event = Event()

            event.add(
                "summary",
                activity.activity
            )

            event.add(
                "location",
                activity.location
            )

            event.add(
                "description",
                activity.description
            )

            event.add(
                "dtstart",
                start_datetime
            )

            event.add(
                "dtend",
                end_datetime
            )

            calendar.add_component(event)

    return calendar.to_ical()