import threading
import time

import pytest

from collectors import collect_concurrent, collect_sequential
from config import load_config
from loaders import load_sensors, read_readings

CONFIG = load_config("SHARED_DATA/config.json")
SENSORS, _ = load_sensors("SHARED_DATA/sensors.csv")

INPUT_FILES = [
    "SHARED_DATA/readings.csv",
    "SHARED_DATA/readings_extended.csv",
    "SHARED_DATA/readings_faults.csv",
]


@pytest.mark.parametrize("path", INPUT_FILES)
def test_sequential_and_concurrent_give_the_same_result(path):
    sequential = collect_sequential(read_readings(path), SENSORS, CONFIG)
    concurrent = collect_concurrent(read_readings(path), SENSORS, CONFIG)
    assert sequential == concurrent
    rows = sorted(r.row for r in concurrent)
    assert rows == list(range(2, len(rows) + 2))  # no record lost or doubled


def test_results_are_sorted_by_time_then_sensor():
    results = collect_concurrent(read_readings("SHARED_DATA/readings.csv"), SENSORS, CONFIG)
    assert [r.sensor_id for r in results] == ["E01", "H01", "T01", "T02"]


def test_concurrent_mode_really_overlaps_and_stays_bounded(monkeypatch):
    """Count how many reads run at the same time: more than 1, at most 4."""
    running = 0
    most = 0
    lock = threading.Lock()  # protects the two counters of this test only
    original_read = type(SENSORS["T01"]).read

    def counting_read(sensor, timeout_seconds):
        nonlocal running, most
        with lock:
            running += 1
            most = max(most, running)
        try:
            return original_read(sensor, timeout_seconds)
        finally:
            with lock:
                running -= 1

    for sensor_class in {type(s) for s in SENSORS.values()}:
        monkeypatch.setattr(sensor_class, "read", counting_read)

    start = time.perf_counter()
    collect_concurrent(read_readings("SHARED_DATA/readings_extended.csv"), SENSORS, CONFIG)
    elapsed = time.perf_counter() - start
    assert 1 < most <= CONFIG["max_workers"]
    assert elapsed < 1.6  # T99 stops at the 1 s timeout, the others overlap
