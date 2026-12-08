import dataclasses
import time

import pytest

from config import load_config
from loaders import load_sensors, read_readings
from processing import parse_number, process_reading

CONFIG = load_config("SHARED_DATA/config.json")
SENSORS, _ = load_sensors("SHARED_DATA/sensors.csv")


def process_file(path):
    """{sensor_id: (status, reason)} for every reading of a file."""
    results = [process_reading(r, SENSORS, CONFIG) for r in read_readings(path)]
    return {r.sensor_id: (r.status, r.reason) for r in results}


def test_reference_result_has_exactly_two_alerts():
    outcome = process_file("SHARED_DATA/readings.csv")
    assert outcome == {
        "T01": ("healthy", ""),
        "T02": ("alert", ""),
        "H01": ("alert", ""),
        "E01": ("healthy", ""),
    }


def test_extended_file_boundaries_disabled_and_timeout():
    outcome = process_file("SHARED_DATA/readings_extended.csv")
    assert outcome["T03"] == ("healthy", "")  # T = 30 is normal
    assert outcome["H02"] == ("healthy", "")  # H = 20 is normal
    assert outcome["E02"] == ("healthy", "")  # E = 500 is normal
    assert outcome["T04"] == ("alert", "")    # T = -2
    assert outcome["H03"] == ("alert", "")    # H = 75
    assert outcome["E03"] == ("alert", "")    # E = 530
    assert outcome["T05"] == ("skipped", "DISABLED")
    assert outcome["T99"] == ("failed", "TIMEOUT")


def test_fault_file_reports_each_error_and_keeps_the_valid_reading():
    start = time.perf_counter()
    outcome = process_file("SHARED_DATA/readings_faults.csv")
    elapsed = time.perf_counter() - start
    assert outcome == {
        "T01": ("failed", "BAD_VALUE"),
        "H01": ("failed", "BAD_TIMESTAMP"),
        "UNKNOWN": ("failed", "UNKNOWN_SENSOR"),
        "T05": ("skipped", "DISABLED"),
        "T99": ("failed", "TIMEOUT"),
        "E01": ("healthy", ""),
    }
    # T99 waits only the 1 s timeout (not 1.6 s), plus E01's 0.18 s.
    assert elapsed < 1.5


@pytest.mark.parametrize("text", ["nan", "inf", "-inf", "", "abc", "12,5"])
def test_values_that_are_not_finite_numbers_are_rejected(text):
    assert parse_number(text) is None


def test_a_result_cannot_be_changed():
    reading = {"row": 2, "sensor_id": "T01", "timestamp": "2026-12-03T09:00:00", "value": "22"}
    result = process_reading(reading, SENSORS, CONFIG)
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.status = "alert"
