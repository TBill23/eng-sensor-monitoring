"""Collect a batch of readings sequentially or concurrently.

Both modes call the same process_reading() and sort with the same rule,
so they must return exactly the same list. Only the way the work is
dispatched is different.
"""
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from processing import Result, process_reading
from sensors import Sensor


def sort_results(results: list[Result]) -> list[Result]:
    """The one fixed order used for every report: time, then sensor, then row."""
    return sorted(results, key=lambda r: (r.timestamp, r.sensor_id, r.row))


def collect_sequential(readings: Iterable[dict], sensors: dict[str, Sensor],
                       config: dict[str, Any]) -> list[Result]:
    """Process the readings one at a time, in file order."""
    results: list[Result] = []
    for reading in readings:
        results.append(process_reading(reading, sensors, config))
    return sort_results(results)


def collect_concurrent(readings: Iterable[dict], sensors: dict[str, Sensor],
                       config: dict[str, Any]) -> list[Result]:
    """Process the readings with a pool of at most max_workers threads.

    Threads help because the work is I/O-bound: a thread spends its time
    waiting for the (simulated) device, and several waits can overlap.

    No shared counter or list is changed by the threads. Each worker only
    returns its own Result, and pool.map() hands them back to the main
    thread, so no record can be lost or counted twice. The timeout is
    enforced inside Sensor.read(), so no thread is ever left waiting.
    """

    def work(reading: dict) -> Result:
        return process_reading(reading, sensors, config)

    with ThreadPoolExecutor(max_workers=config["max_workers"]) as pool:
        results = list(pool.map(work, readings))
    return sort_results(results)
