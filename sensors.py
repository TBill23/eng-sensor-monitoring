"""Sensor classes: one abstract base class and three sensor types."""
import time
from abc import ABC, abstractmethod

# The "thresholds" part of config.json, e.g. {"energy": {"max": 500}, ...}
Thresholds = dict[str, dict[str, float]]


def is_out_of_range(value: float, low: float | None, high: float | None) -> bool:
    """Pure function: True if value is outside [low, high].

    low or high can be None, which means "no limit on that side".
    The limits themselves are normal values: T=30 and E=500 are not alerts.
    """
    if low is not None and value < low:
        return True
    if high is not None and value > high:
        return True
    return False


class Sensor(ABC):
    """What every sensor has and can do.

    The attributes are "private" (leading underscore) and can only be read
    through properties, so nothing outside the class can change a sensor.
    """

    sensor_type = "unknown"

    def __init__(self, sensor_id: str, location: str, delay_ms: int, enabled: bool) -> None:
        """
        :raises ValueError: for an empty ID or a negative delay, so an invalid
            sensor cannot exist even when it is created outside loaders.py
        """
        if not sensor_id:
            raise ValueError("sensor_id must not be empty")
        if delay_ms < 0:
            raise ValueError(f"delay_ms must not be negative, got {delay_ms}")
        self._sensor_id = sensor_id
        self._location = location
        self._delay_ms = delay_ms
        self._enabled = enabled

    @property
    def sensor_id(self) -> str:
        return self._sensor_id

    @property
    def location(self) -> str:
        return self._location

    @property
    def delay_ms(self) -> int:
        return self._delay_ms

    @property
    def enabled(self) -> bool:
        return self._enabled

    @abstractmethod
    def limits(self, thresholds: Thresholds) -> tuple[float | None, float | None]:
        """Return (low, high) for this sensor type. Each subclass decides."""

    def is_alert(self, value: float, thresholds: Thresholds) -> bool:
        """True if value is outside this sensor's limits.

        This method works for every subclass because it asks self.limits()
        and does not need to know which type of sensor it is (polymorphism).
        """
        low, high = self.limits(thresholds)
        return is_out_of_range(value, low, high)

    def read(self, timeout_seconds: float) -> bool:
        """Simulate waiting for the device to answer.

        The device needs delay_ms to answer, but we never wait longer than
        the timeout. So a slow sensor cannot block a worker thread forever.

        :return: True if the device answered in time, False on timeout
        """
        delay_seconds = self._delay_ms / 1000
        time.sleep(min(delay_seconds, timeout_seconds))
        return delay_seconds <= timeout_seconds


class TemperatureSensor(Sensor):
    sensor_type = "temperature"

    def limits(self, thresholds: Thresholds) -> tuple[float | None, float | None]:
        section = thresholds["temperature"]
        return section["min"], section["max"]


class HumiditySensor(Sensor):
    sensor_type = "humidity"

    def limits(self, thresholds: Thresholds) -> tuple[float | None, float | None]:
        section = thresholds["humidity"]
        return section["min"], section["max"]


class EnergySensor(Sensor):
    sensor_type = "energy"

    def limits(self, thresholds: Thresholds) -> tuple[float | None, float | None]:
        # Energy has only a maximum.
        return None, thresholds["energy"]["max"]


# Used when we read sensors.csv: sensor_type text -> class to create.
SENSOR_CLASSES: dict[str, type[Sensor]] = {
    "temperature": TemperatureSensor,
    "humidity": HumiditySensor,
    "energy": EnergySensor,
}
