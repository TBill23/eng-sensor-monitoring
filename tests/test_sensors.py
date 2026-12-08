import time

import pytest

from config import load_config
from sensors import EnergySensor, HumiditySensor, Sensor, TemperatureSensor, is_out_of_range

THRESHOLDS = load_config("SHARED_DATA/config.json")["thresholds"]


def test_boundary_values_are_not_alerts():
    assert not TemperatureSensor("T03", "Library", 140, True).is_alert(30, THRESHOLDS)
    assert not TemperatureSensor("T03", "Library", 140, True).is_alert(0, THRESHOLDS)
    assert not HumiditySensor("H02", "Library", 160, True).is_alert(20, THRESHOLDS)
    assert not HumiditySensor("H02", "Library", 160, True).is_alert(70, THRESHOLDS)
    assert not EnergySensor("E02", "Workshop", 180, True).is_alert(500, THRESHOLDS)


def test_values_outside_the_limits_are_alerts():
    assert TemperatureSensor("T02", "Lab-B", 150, True).is_alert(35, THRESHOLDS)
    assert TemperatureSensor("T04", "Workshop", 170, True).is_alert(-1, THRESHOLDS)
    assert HumiditySensor("H01", "Lab-A", 110, True).is_alert(72, THRESHOLDS)
    assert HumiditySensor("H01", "Lab-A", 110, True).is_alert(19.9, THRESHOLDS)
    assert EnergySensor("E03", "Lab-C", 150, True).is_alert(501, THRESHOLDS)


def test_energy_has_no_lower_limit():
    assert not EnergySensor("E01", "Lab-B", 180, True).is_alert(-1000, THRESHOLDS)


def test_pure_function():
    assert is_out_of_range(5, 0, 10) is False
    assert is_out_of_range(11, 0, 10) is True
    assert is_out_of_range(-1, None, 10) is False


def test_base_class_cannot_be_created():
    with pytest.raises(TypeError):
        Sensor("X01", "Nowhere", 0, True)


def test_attributes_are_read_only():
    sensor = TemperatureSensor("T01", "Lab-A", 120, True)
    with pytest.raises(AttributeError):
        sensor.sensor_id = "HACK"
    assert sensor.sensor_id == "T01"


def test_read_in_time():
    assert TemperatureSensor("T01", "Lab-A", 10, True).read(1.0) is True


def test_slow_sensor_times_out_without_waiting_its_full_delay():
    slow = TemperatureSensor("T99", "Remote-Room", 1600, True)
    start = time.perf_counter()
    answered = slow.read(0.2)
    elapsed = time.perf_counter() - start
    assert answered is False
    assert elapsed < 1.0  # waited about 0.2 s, not 1.6 s


@pytest.mark.parametrize("sensor_id, delay_ms", [("", 100), ("T01", -1)])
def test_invalid_sensor_cannot_be_created(sensor_id, delay_ms):
    with pytest.raises(ValueError):
        TemperatureSensor(sensor_id, "Lab-A", delay_ms, True)
