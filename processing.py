"""Check one reading and decide its result.

Both collectors (sequential and concurrent) call the same function,
process_reading(), so the two modes cannot disagree on any decision.
"""
import logging
import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sensors import Sensor

logger = logging.getLogger(__name__)

HEALTHY = "healthy"
ALERT = "alert"
FAILED = "failed"
SKIPPED = "skipped"


@dataclass(frozen=True)
class Result:
    """The outcome of one reading.

    frozen=True: a result cannot be changed after it is created, so no
    thread can corrupt a result that is already stored.
    `value` keeps the original text from the file, so nothing is lost even
    when the value is not a number.
    """

    row: int
    sensor_id: str
    timestamp: str
    value: str
    status: str
    reason: str = ""


def parse_number(text: str) -> float | None:
    """Return the text as a float, or None if it is not a finite number."""
    try:
        number = float(text)
    except ValueError:
        return None
    if not math.isfinite(number):  # "nan" and "inf" are not real readings
        return None
    return number


def is_iso_timestamp(text: str) -> bool:
    """True if text is a valid ISO timestamp such as 2026-12-03T09:00:00."""
    try:
        datetime.fromisoformat(text)
    except ValueError:
        return False
    return True


def process_reading(reading: dict, sensors: dict[str, Sensor], config: dict[str, Any]) -> Result:
    """Run the checks in a fixed order. The first failed check decides.

    Cheap checks come first, so we never "read" a sensor for an input that
    is already invalid, and a disabled sensor is never read.

    :param reading: dict from loaders.read_readings()
    :param sensors: {sensor_id: Sensor} from loaders.load_sensors()
    :param config: checked config dict
    :return: a Result
    """

    def result(status: str, reason: str = "") -> Result:
        if status == FAILED:
            logger.warning("row %d (%s): %s", reading["row"], reading["sensor_id"], reason)
        elif status == SKIPPED:
            logger.info("row %d (%s): %s", reading["row"], reading["sensor_id"], reason)
        return Result(reading["row"], reading["sensor_id"], reading["timestamp"],
                      reading["value"], status, reason)

    sensor = sensors.get(reading["sensor_id"])
    if sensor is None:
        return result(FAILED, "UNKNOWN_SENSOR")
    if not sensor.enabled:
        return result(SKIPPED, "DISABLED")

    value = parse_number(reading["value"])
    if value is None:
        return result(FAILED, "BAD_VALUE")
    if not is_iso_timestamp(reading["timestamp"]):
        return result(FAILED, "BAD_TIMESTAMP")

    if not sensor.read(config["timeout_seconds"]):
        return result(FAILED, "TIMEOUT")

    if sensor.is_alert(value, config["thresholds"]):
        return result(ALERT)
    return result(HEALTHY)
