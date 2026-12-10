from datetime import date
from pipeline.mcp_client import get_weather
from pipeline.orchestrator import filter_weather_for_trip

def test_weather_retrieval():
    result = get_weather("Paris")

    assert "location" in result
    assert "weather" in result

    assert result["location"]["name"] == "Paris"

    assert "current" in result["weather"]
    assert "daily" in result["weather"]

    assert len(result["weather"]["daily"]["time"]) == 3

def test_all_trip_dates_have_forecasts():
    weather_data = {
        "current": {"temperature_2m": 20},
        "daily": {
            "time": ["2026-12-07", "2026-12-08"],
            "temperature_2m_max": [22, 24],
            "temperature_2m_min": [15, 17]
        }
    }

    weather, notice = filter_weather_for_trip(
        weather_data,
        date(2026, 12, 7),
        2
    )

    assert len(weather["daily"]["time"]) == 2
    assert "available for all" in notice

def test_only_some_trip_dates_have_forecasts():
    weather_data = {
        "current": {},
        "daily": {
            "time": ["2026-12-07", "2026-12-08"],
            "temperature_2m_max": [22, 24]
        }
    }

    weather, notice = filter_weather_for_trip(
        weather_data,
        date(2026, 12, 7),
        3
    )

    assert weather["daily"]["time"] == [
        "2026-12-07",
        "2026-12-08"
    ]
    assert "only for these trip dates" in notice
    assert "2026-12-09" not in weather["daily"]["time"]

def test_no_trip_dates_have_forecasts():
    weather_data = {
        "current": {"temperature_2m": 20},
        "daily": {
            "time": ["2026-12-01", "2026-12-02"],
            "temperature_2m_max": [22, 24]
        }
    }

    weather, notice = filter_weather_for_trip(
        weather_data,
        date(2026, 12, 10),
        2
    )

    assert weather["daily"]["time"] == []
    assert "No weather forecast is available" in notice