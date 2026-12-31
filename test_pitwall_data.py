# test_pitwall_data.py
# Tests for the Pit Wall dashboard data layer (new file; the original tests are untouched).
from pitwall_data import build_dashboard, car_status


def test_flag_flips_at_exactly_80_percent():
    assert car_status({"id": "A", "odometer": 11999, "last_service_km": 0})["due"] is False
    assert car_status({"id": "B", "odometer": 12000, "last_service_km": 0})["due"] is True


def test_traffic_light_colours():
    assert car_status({"id": "A", "odometer": 3000, "last_service_km": 0})["status"] == "green"
    assert car_status({"id": "B", "odometer": 10000, "last_service_km": 0})["status"] == "amber"
    assert car_status({"id": "C", "odometer": 14900, "last_service_km": 0})["status"] == "red"


def test_missing_reading_is_unknown_not_due():
    result = car_status({"id": "D", "odometer": 92000})
    assert result["status"] == "unknown" and result["due"] is False


def test_banner_matches_the_history():
    data = build_dashboard()
    banner = data["banner"]
    assert len(data["cars"]) == 120
    assert banner["broke_down"] == 26
    assert banner["missed_by_rule"] == 9
    assert banner["caught_by_both"] >= banner["caught_by_rule"]
    assert data["rules"]["interval_km"] == 15000 and data["rules"]["warn_at_percent"] == 80
