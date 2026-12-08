"""Read sensors.csv and the readings files."""
import csv
import logging
from collections.abc import Iterator
from pathlib import Path

from sensors import SENSOR_CLASSES, Sensor

# One problem in sensors.csv: (line, sensor_id, reason)
Problem = tuple[int, str, str]

logger = logging.getLogger(__name__)


def load_sensors(path: str | Path) -> tuple[dict[str, Sensor], list[Problem]]:
    """Create one sensor object for every valid row of sensors.csv.

    A bad row does not stop the program: it is recorded in `problems`,
    logged as a warning, and skipped. For a duplicated ID the first row wins.

    :return: (sensors, problems) where sensors is {sensor_id: Sensor}
        and problems is a list of (line, sensor_id, reason)
    """
    sensors: dict[str, Sensor] = {}
    problems: list[Problem] = []
    # utf-8-sig also reads files saved by Excel (they start with a BOM).
    with open(path, newline="", encoding="utf-8-sig") as file:
        for line, row in enumerate(csv.DictReader(file), start=2):
            sensor, reason = make_sensor(row, sensors)
            if sensor is None:
                sensor_id = (row.get("sensor_id") or "").strip()
                problems.append((line, sensor_id, reason))
                logger.warning("sensors.csv line %d (%s): %s", line, sensor_id, reason)
            else:
                sensors[sensor.sensor_id] = sensor
    return sensors, problems


def make_sensor(row: dict[str, str | None],
                existing: dict[str, Sensor]) -> tuple[Sensor | None, str]:
    """Turn one CSV row into a sensor.

    :param row: dict from csv.DictReader (a missing column gives None)
    :param existing: sensors already created, to find duplicate IDs
    :return: (sensor, "") if the row is valid, otherwise (None, reason)
    """
    sensor_id = (row.get("sensor_id") or "").strip()
    sensor_type = (row.get("sensor_type") or "").strip().lower()
    location = (row.get("location") or "").strip()
    delay_text = (row.get("delay_ms") or "").strip()
    enabled_text = (row.get("enabled") or "").strip().lower()

    if sensor_id == "":
        return None, "empty sensor_id"
    if sensor_id in existing:
        return None, "duplicate sensor_id, first one kept"
    if sensor_type not in SENSOR_CLASSES:
        return None, f"unknown sensor_type {sensor_type!r}"
    # isdecimal(), not isdigit(): "²".isdigit() is True but int("²") crashes.
    if not delay_text.isdecimal():  # also False for "", "-5" and "1.5"
        return None, f"invalid delay_ms {delay_text!r}"
    if enabled_text not in ("true", "false"):
        return None, f"invalid enabled {enabled_text!r}"

    sensor_class = SENSOR_CLASSES[sensor_type]
    sensor = sensor_class(sensor_id, location, int(delay_text), enabled_text == "true")
    return sensor, ""


def read_readings(path: str | Path) -> Iterator[dict]:
    """Generator: give back the readings one at a time.

    The values stay as text here; checking them is the job of processing.py.
    Each reading also remembers its line in the file, for the failure report.
    """
    with open(path, newline="", encoding="utf-8-sig") as file:
        for line, row in enumerate(csv.DictReader(file), start=2):
            yield {
                "row": line,
                "sensor_id": (row.get("sensor_id") or "").strip(),
                "timestamp": (row.get("timestamp") or "").strip(),
                "value": (row.get("value") or "").strip(),
            }
