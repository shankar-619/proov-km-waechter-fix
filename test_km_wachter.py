# test_km_wachter.py
import pytest

from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent


def test_almost_due_car_is_flagged():
    # A car at 14,900 of its 15,000 km window is about 99% worn and MUST be flagged.
    assert needs_service({"id": "VOS-4471", "odometer": 14900, "last_service_km": 0}) is True


def test_missing_reading_is_not_treated_as_zero():
    # A car with NO last-service reading must not be treated as fully worn.
    assert needs_service({"id": "VOS-7788", "odometer": 92000}) is False


def test_wear_percent_below_interval():
    assert wear_percent(7500, SERVICE_INTERVAL_KM) == pytest.approx(50.0)
    assert wear_percent(14900, SERVICE_INTERVAL_KM) == pytest.approx(99.3333, abs=1e-3)


def test_wear_percent_at_interval():
    assert wear_percent(SERVICE_INTERVAL_KM, SERVICE_INTERVAL_KM) == pytest.approx(100.0)


def test_wear_percent_above_interval():
    assert wear_percent(22500, SERVICE_INTERVAL_KM) == pytest.approx(150.0)


def test_rules_are_unchanged():
    assert SERVICE_INTERVAL_KM == 15000
    assert WARN_AT_PERCENT == 80


def test_flag_threshold_is_80_percent():
    # 80% of 15,000 km is 12,000 km: just below is not flagged, exactly at it is.
    assert needs_service({"id": "A", "odometer": 11999, "last_service_km": 0}) is False
    assert needs_service({"id": "B", "odometer": 12000, "last_service_km": 0}) is True
